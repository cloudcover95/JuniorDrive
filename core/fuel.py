# SPDX-License-Identifier: MIT
"""fuel236 - dyno fuel sim for JuniorDrive.

Cloud 2027-01-01: add fuel sim to dyno live, lean
optimizations codified. Beside dyno173 core/dyno.py:
same power formula, same hard bound. Descriptive
sim only; no ECU write, flash, actuation, or advice.

Lean (lean233/mask232/opt220 lessons): integer
milli hot path, float/bool refused, fuel constants
one tuple table, prepare() validates once, step()
returns an int tuple (no dict/bool soup per step),
summary() skips dict/seal (close=None, not a
record), vote_mask int with bools only at the
record boundary, seal once per run not per step.
Native rung only after bit-exact parity + probe
skip_absent; watts unmeasured.

Model, labelled: fuel flow from shaft power and
brake efficiency, fuel_mg_s = P_w*1e6/(eta_milli*
lhv_milli_mj_kg). Idle/accessory/enrichment-transient
fuel not modelled; zero power = passed, no call.
Air-side estimator air_fuel_mg_s cross-checks via
stoich*lambda. Fuel constants are approx textbook
values; operator override in prepare(), labelled
custom. Duty over 1000 milli is held, never trimmed.
Lambda trit deadband 20 milli abstains. Tank use
integrated over dt_ms. JUNIOR_SVD=0, flags sealed.
MIT, stdlib, pure, no I/O. Copy anywhere:
  python3 fuel.py
  python3 -m unittest test_fuel
AS IS, not responsible; see docs/FUEL.md.
"""
from __future__ import annotations
import hashlib, json

SCHEMA = "drive-fuel/1"
JUNIOR_SVD = 0
FLAG_NAMES = ("actuate", "advice", "ecu_write",
              "executed", "fetch", "flash",
              "hardware_present", "model_pull",
              "socket", "train")
FLAG_MASK = 0
VOTE_NAMES = ("read_only", "no_flash", "int_milli",
              "duty_bounded", "tank_bounded",
              "operator_hardware")
VOTE_ALL = (1 << len(VOTE_NAMES)) - 1
DECISIONS = ("passed", "photon", "etched", "held")
# name, stoich_milli, density_milli_kg_l, lhv_milli_mj_kg
# approx textbook constants, override labelled custom
FUELS = (
    ("gasoline", 14700, 737, 44000),
    ("e85", 9800, 785, 29400),
    ("diesel", 14500, 835, 42500),
    ("methanol", 6460, 792, 19900),
)
LAMBDA_DEADBAND_MILLI = 20
DUTY_TIGHT_MILLI = 850   # candidate, labelled
DUTY_MAX_MILLI = 1000
FUEL_DEADBAND_MILLI_L = 500


class FuelViolation(RuntimeError):
    pass


def _int(v, n, lo=None, hi=None):
    if isinstance(v, bool) or not isinstance(v, int):
        raise FuelViolation(n)
    if lo is not None and v < lo:
        raise FuelViolation(n)
    if hi is not None and v > hi:
        raise FuelViolation(n)
    return v


def prepare(fuel="gasoline", injectors=4,
            flow_milli_cc_min=550000, tank_milli_l=50000,
            stoich_milli=None, density_milli_kg_l=None,
            lhv_milli_mj_kg=None):
    """Validate once -> cfg tuple, reused per step.

    cfg: (fuel, stoich, density, lhv, injectors,
    flow_milli_cc_min, tank_milli_l, custom_mask)
    custom_mask bits: 1 stoich, 2 density, 4 lhv.
    Unknown fuel refused; overrides int-validated.
    """
    row = None
    for r in FUELS:
        if r[0] == fuel:
            row = r
            break
    if row is None:
        raise FuelViolation("fuel")
    custom = 0
    stoich, density, lhv = row[1], row[2], row[3]
    if stoich_milli is not None:
        stoich = _int(stoich_milli, "stoich_milli", 1000, 30000)
        custom |= 1
    if density_milli_kg_l is not None:
        density = _int(density_milli_kg_l,
                       "density_milli_kg_l", 500, 1200)
        custom |= 2
    if lhv_milli_mj_kg is not None:
        lhv = _int(lhv_milli_mj_kg, "lhv_milli_mj_kg",
                   5000, 60000)
        custom |= 4
    return (fuel, stoich, density, lhv,
            _int(injectors, "injectors", 1, 16),
            _int(flow_milli_cc_min, "flow_milli_cc_min", 1),
            _int(tank_milli_l, "tank_milli_l", 0),
            custom)


def power_milli_kw(rpm, torque_milli_nm):
    """Dyno173 parity: P = torque x omega, milli-kW."""
    _int(rpm, "rpm", 0)
    _int(torque_milli_nm, "torque_milli_nm", 0)
    return torque_milli_nm * rpm * 10472 // 100000000


def lambda_trit(lambda_milli):
    """+1 lean, -1 rich, 0 deadband abstain."""
    _int(lambda_milli, "lambda_milli", 1)
    if lambda_milli > 1000 + LAMBDA_DEADBAND_MILLI:
        return 1
    if lambda_milli < 1000 - LAMBDA_DEADBAND_MILLI:
        return -1
    return 0


def air_fuel_mg_s(cfg, air_mg_s, lambda_milli):
    """Air-side estimator: fuel = air/(stoich*lambda)."""
    _int(air_mg_s, "air_mg_s", 0)
    _int(lambda_milli, "lambda_milli", 1)
    return air_mg_s * 1000000 // (cfg[1] * lambda_milli)


def step(cfg, rpm, torque_milli_nm, lambda_milli,
         eta_milli, dt_ms):
    """One sim step -> int tuple, no dict on hot path.

    (power_milli_kw, fuel_mg_s, milli_cc_min,
     duty_milli, bsfc_milli_g_kwh, lambda_trit,
     decision_code, fuel_mg_step)
    decision_code indexes DECISIONS. Duty>1000 held,
    never trimmed; zero power passed, no fuel call.
    """
    _int(lambda_milli, "lambda_milli", 1)
    _int(eta_milli, "eta_milli", 1, 1000)
    _int(dt_ms, "dt_ms", 0)
    p = power_milli_kw(rpm, torque_milli_nm)
    trit = lambda_trit(lambda_milli)
    if p == 0:
        return (0, 0, 0, 0, 0, trit, 0, 0)
    fuel_mg_s = p * 1000000 // (eta_milli * cfg[3])
    milli_cc_min = fuel_mg_s * 60000 // cfg[2]
    duty = milli_cc_min * 1000 // (cfg[4] * cfg[5])
    bsfc = fuel_mg_s * 3600000 // p
    if duty > DUTY_MAX_MILLI:
        code = 3
    elif duty > DUTY_TIGHT_MILLI:
        code = 1
    else:
        code = 2
    return (p, fuel_mg_s, milli_cc_min, duty, bsfc,
            trit, code, fuel_mg_s * dt_ms // 1000)


def _totals(cfg, samples):
    n = len(samples)
    if n == 0:
        raise FuelViolation("samples")
    counts = [0, 0, 0, 0]
    total_mg = peak_p = peak_duty = total_dt = 0
    for s in samples:
        if not isinstance(s, (list, tuple)) or len(s) != 5:
            raise FuelViolation("sample5")
        r = step(cfg, s[0], s[1], s[2], s[3], s[4])
        counts[r[6]] += 1
        total_mg += r[7]
        total_dt += s[4]
        if r[0] > peak_p:
            peak_p = r[0]
        if r[3] > peak_duty:
            peak_duty = r[3]
    used_milli_l = total_mg // cfg[2]
    avg_mg_s = total_mg * 1000 // total_dt if total_dt else 0
    remain_mg = cfg[6] * cfg[2] - total_mg
    endurance_ms = (remain_mg * 1000 // avg_mg_s
                    if avg_mg_s and remain_mg > 0 else 0)
    return (n, counts, total_mg, used_milli_l, peak_p,
            peak_duty, avg_mg_s, endurance_ms)


def summary(cfg, samples):
    """Screening path: counts/totals, no seal.

    close=None labelled; not a record.
    """
    n, counts, total_mg, used, peak_p, peak_duty, \
        avg, endurance = _totals(cfg, samples)
    return {"schema": SCHEMA, "fuel": cfg[0], "n": n,
            "passed": counts[0], "photon": counts[1],
            "etched": counts[2], "held": counts[3],
            "denominator": n, "total_mg": total_mg,
            "used_milli_l": used,
            "peak_milli_kw": peak_p,
            "peak_duty_milli": peak_duty,
            "avg_fuel_mg_s": avg,
            "endurance_ms": endurance,
            "close": None, "record": False}


def record(cfg, samples, prev_close="0" * 64, synthetic=1):
    """Sealed run record; bools only at this boundary."""
    _int(synthetic, "synthetic", 0, 1)
    if not isinstance(prev_close, str) \
            or len(prev_close) != 64:
        raise FuelViolation("prev_close")
    s = summary(cfg, samples)
    votes = VOTE_ALL
    if s["held"]:
        votes &= ~8          # duty_bounded fails
    if s["used_milli_l"] > cfg[6]:
        votes &= ~16         # tank_bounded fails
    body = {"schema": SCHEMA, "fuel": cfg[0],
            "stoich_milli": cfg[1],
            "density_milli_kg_l": cfg[2],
            "lhv_milli_mj_kg": cfg[3],
            "injectors": cfg[4],
            "flow_milli_cc_min": cfg[5],
            "tank_milli_l": cfg[6],
            "custom_mask": cfg[7],
            "n": s["n"], "passed": s["passed"],
            "photon": s["photon"], "etched": s["etched"],
            "held": s["held"], "denominator": s["n"],
            "total_mg": s["total_mg"],
            "used_milli_l": s["used_milli_l"],
            "peak_milli_kw": s["peak_milli_kw"],
            "peak_duty_milli": s["peak_duty_milli"],
            "avg_fuel_mg_s": s["avg_fuel_mg_s"],
            "endurance_ms": s["endurance_ms"],
            "vote_mask": votes,
            "votes": {nm: bool(votes >> i & 1)
                      for i, nm in enumerate(VOTE_NAMES)},
            "allow": votes == VOTE_ALL,
            "flag_mask": FLAG_MASK,
            "flags": {nm: False for nm in FLAG_NAMES},
            "junior_svd": 0, "train": False,
            "weights_absent": True,
            "synthetic": bool(synthetic),
            "prev_close": prev_close}
    raw = json.dumps(body, sort_keys=True,
                     separators=(",", ":")).encode()
    body["close_256"] = hashlib.sha256(raw).hexdigest()
    body["close"] = body["close_256"][:16]
    return body


def verify(rec):
    """Recompute seal; tamper or flag flip breaks it."""
    if rec.get("flag_mask") != 0 or rec.get("junior_svd") != 0:
        return False
    body = {k: v for k, v in rec.items()
            if k not in ("close", "close_256")}
    raw = json.dumps(body, sort_keys=True,
                     separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest() \
        == rec.get("close_256") \
        and rec.get("close") == rec["close_256"][:16]


def compare(base, new):
    """Descriptive fuel compare; deadband abstains.

    Trit on used_milli_l delta, magnitude outside.
    """
    d = new["used_milli_l"] - base["used_milli_l"]
    if d > FUEL_DEADBAND_MILLI_L:
        trit = 1
    elif d < -FUEL_DEADBAND_MILLI_L:
        trit = -1
    else:
        trit = 0
    return {"base_fuel": base["fuel"],
            "new_fuel": new["fuel"],
            "delta_milli_l": d, "trit": trit}


def bench():
    """Synthetic labelled bench, deterministic n=400."""
    cfg = prepare()
    samples = [(2000 + (i % 40) * 125,
                180000 + (i % 25) * 4000,
                900 + (i % 16) * 10,
                280 + (i % 7) * 10, 100)
               for i in range(400)]
    rec = record(cfg, samples)
    return {"n": rec["n"], "passed": rec["passed"],
            "photon": rec["photon"],
            "etched": rec["etched"], "held": rec["held"],
            "used_milli_l": rec["used_milli_l"],
            "peak_milli_kw": rec["peak_milli_kw"],
            "peak_duty_milli": rec["peak_duty_milli"],
            "allow": rec["allow"],
            "chain_ok": verify(rec),
            "close": rec["close"], "synthetic": True}


if __name__ == "__main__":
    print(json.dumps(bench(), sort_keys=True))
