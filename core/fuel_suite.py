# SPDX-License-Identifier: MIT
"""suite237 - fuel aligned to research suite, dense.

Cloud 2027-01-01: align fuel236 dyno sim to the
research suite capability-dense. Standalone clone
of the fuel236 core (same formulas, parity tested
against fuel236 bench close inputs), plus every
live suite surface in one file, no sibling import:

- plane217/align218: 6 planes x dim64 trit rows,
  present_mask, absent plane null never zero row;
  channels os=power vault=bsfc notes=lambda
  media=duty cad=fuel_mg_s stock=cc_min, bucket64
  mean bins, junior_absmean Winsor-P95 quantize,
  gamma milli outside, hard split_id.
- mask232/opt220: pos/neg uint64 masks, popcount
  scorer 11dot-9ham gate-320 tie photon-held,
  Gaia I2_S 0x24 internal, MS 0x49 export-only,
  bit-sliced column fold, summary close=None.
- glass219: Descartes reflect x/y/z + invert fold
  diagnostics, denominator present*4, analogue.
- quant226: close-linked quant ledger per plane,
  embed tied float_bytes=0, trit_bytes counted,
  gamma_scope per_channel, verify chain.
- desk207: descriptive consensus across the 4
  fuels, paper only, abstentions in denominator,
  outcome hit/miss/abstain scoring. No advice.
- desktop216: one-tab telemetry row, MCE rails
  temporals/actives strand-qualified (bare
  refused), pipe chips with honest denominators.
- pulse229/231: variables registry sealed vs
  candidate, unknown/sealed override raises,
  vote_mask pore deny=held candidate not wired,
  juniorllm-inference-run/1 record with plane,
  masks, packed row, split_id.
- edge210: probe mlx/metal/neon/c11 skip_absent,
  native only after bit-exact parity, watts
  unmeasured. Lean233: int milli hot path,
  float/bool refused, seal once per record.

Descriptive sim only. ecu_write/flash/actuate/
advice/train false sealed, JUNIOR_SVD=0, weights
absent, hardware absent, goldend slot28 protocol
consumed never forked, registry 28/22. MIT,
stdlib, pure, no I/O. Copy anywhere:
  python3 suite.py
  python3 -m unittest test_suite
AS IS, not responsible; see docs/FUEL_SUITE.md.
"""
from __future__ import annotations
import hashlib, json

SCHEMA = "drive-fuel-suite/1"
DIM = 64
GATE = -320
HORIZON_MZ = 2000
JUNIOR_SVD = 0
PLANES = ("os", "vault", "notes", "media", "cad", "stock")
CHANNELS = ("power_milli_kw", "bsfc_milli_g_kwh",
            "lambda_trit_milli", "duty_milli",
            "fuel_mg_s", "milli_cc_min")
FULL = (1 << DIM) - 1
FLAG_NAMES = ("actuate", "advice", "ecu_write",
              "executed", "fetch", "flash",
              "hardware_present", "model_pull",
              "socket", "train")
FLAG_MASK = 0
VOTE_NAMES = ("present_min", "best_etched",
              "margin_ok", "fold_etched",
              "duty_bounded", "gamma_present")
VOTE_ALL = (1 << len(VOTE_NAMES)) - 1
DECISIONS = ("passed", "photon", "etched", "held")
FUELS = (
    ("gasoline", 14700, 737, 44000),
    ("e85", 9800, 785, 29400),
    ("diesel", 14500, 835, 42500),
    ("methanol", 6460, 792, 19900),
)
LAMBDA_DEADBAND_MILLI = 20
DUTY_TIGHT_MILLI = 850
DUTY_MAX_MILLI = 1000
FUEL_DEADBAND_MILLI_L = 500
PROBES = ("mlx", "metal", "neon", "c11")
RAILS = ("mce:temporals", "mce:actives")
PIPES = ("dyno", "fuel", "inference", "ledger",
         "desktop", "desk")
SEALED = {"gate": GATE, "horizon_mz": HORIZON_MZ,
          "scorer": "11dot-9ham", "train": False,
          "ecu_write": False, "flash": False,
          "actuate": False, "advice": False,
          "junior_svd": 0, "embed_mode": "tied",
          "gamma_scope": "per_channel"}
CANDIDATE = {"margin_thr": 40, "present_min": 3,
             "duty_tight_milli": DUTY_TIGHT_MILLI}
ROADMAP = (
    ("plane_wire", "pore plane votes wired"),
    ("c11_scorer", "C11 popcount parity+probe"),
    ("metal_masks", "Metal uint64 parity+probe"),
    ("watts", "M4 watts measured labelled"),
    ("dyno_hw", "operator dyno data mounted"),
    ("ui_tab", "desktop one-tab wired live"),
    ("desk_live", "desk outcome records real"),
    ("release", "explicit release cut"),
)


class SuiteViolation(RuntimeError):
    pass


def _int(v, n, lo=None, hi=None):
    if isinstance(v, bool) or not isinstance(v, int):
        raise SuiteViolation(n)
    if lo is not None and v < lo:
        raise SuiteViolation(n)
    if hi is not None and v > hi:
        raise SuiteViolation(n)
    return v


def _mask(v, n):
    _int(v, n, 0, FULL)
    return v


def _split(s):
    if not isinstance(s, str) or not s:
        raise SuiteViolation("split_id")
    return s


def seal(body):
    raw = json.dumps(body, sort_keys=True,
                     separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def resolve_vars(overrides=None):
    """Candidate dials only; sealed override raises."""
    out = dict(CANDIDATE)
    if overrides:
        if not isinstance(overrides, dict):
            raise SuiteViolation("overrides")
        for k, v in overrides.items():
            if k in SEALED:
                raise SuiteViolation("sealed:" + k)
            if k not in CANDIDATE:
                raise SuiteViolation("unknown:" + str(k))
            out[k] = _int(v, k, 0, 100000)
    return out


# --- fuel236 core clone, formula parity ---
def prepare(fuel="gasoline", injectors=4,
            flow_milli_cc_min=550000, tank_milli_l=50000,
            stoich_milli=None, density_milli_kg_l=None,
            lhv_milli_mj_kg=None):
    row = None
    for r in FUELS:
        if r[0] == fuel:
            row = r
            break
    if row is None:
        raise SuiteViolation("fuel")
    custom = 0
    stoich, density, lhv = row[1], row[2], row[3]
    if stoich_milli is not None:
        stoich = _int(stoich_milli, "stoich_milli",
                      1000, 30000)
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
            _int(flow_milli_cc_min,
                 "flow_milli_cc_min", 1),
            _int(tank_milli_l, "tank_milli_l", 0),
            custom)


def power_milli_kw(rpm, torque_milli_nm):
    _int(rpm, "rpm", 0)
    _int(torque_milli_nm, "torque_milli_nm", 0)
    return torque_milli_nm * rpm * 10472 // 100000000


def lambda_trit(lambda_milli):
    _int(lambda_milli, "lambda_milli", 1)
    if lambda_milli > 1000 + LAMBDA_DEADBAND_MILLI:
        return 1
    if lambda_milli < 1000 - LAMBDA_DEADBAND_MILLI:
        return -1
    return 0


def air_fuel_mg_s(cfg, air_mg_s, lambda_milli):
    _int(air_mg_s, "air_mg_s", 0)
    _int(lambda_milli, "lambda_milli", 1)
    return air_mg_s * 1000000 // (cfg[1] * lambda_milli)


def step(cfg, rpm, torque_milli_nm, lambda_milli,
         eta_milli, dt_ms):
    """Int tuple, fuel236 parity. See fuel236 step."""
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


def _steps(cfg, samples):
    if not samples:
        raise SuiteViolation("samples")
    out = []
    for s in samples:
        if not isinstance(s, (list, tuple)) or len(s) != 5:
            raise SuiteViolation("sample5")
        out.append(step(cfg, s[0], s[1], s[2], s[3], s[4]))
    return out


def summary(cfg, samples):
    """Screening path, close=None, not a record."""
    rows = _steps(cfg, samples)
    counts = [0, 0, 0, 0]
    total_mg = peak_p = peak_duty = total_dt = 0
    for s, r in zip(samples, rows):
        counts[r[6]] += 1
        total_mg += r[7]
        total_dt += s[4]
        peak_p = max(peak_p, r[0])
        peak_duty = max(peak_duty, r[3])
    used = total_mg // cfg[2]
    avg = total_mg * 1000 // total_dt if total_dt else 0
    remain = cfg[6] * cfg[2] - total_mg
    endurance = (remain * 1000 // avg
                 if avg and remain > 0 else 0)
    return {"schema": SCHEMA, "fuel": cfg[0],
            "n": len(rows), "passed": counts[0],
            "photon": counts[1], "etched": counts[2],
            "held": counts[3], "denominator": len(rows),
            "total_mg": total_mg, "used_milli_l": used,
            "peak_milli_kw": peak_p,
            "peak_duty_milli": peak_duty,
            "avg_fuel_mg_s": avg,
            "endurance_ms": endurance,
            "close": None, "record": False}


# --- plane rows: bucket64 + junior_absmean ---
def bucket64(values):
    vals = [_int(v, "milli") for v in values]
    if not vals:
        raise SuiteViolation("values")
    n = len(vals)
    out = []
    for j in range(DIM):
        lo = j * n // DIM
        hi = max(lo + 1, (j + 1) * n // DIM)
        seg = vals[lo:min(hi, n)] or [vals[-1]]
        out.append(sum(seg) // len(seg))
    return out


def quantize64(values):
    """junior_absmean Winsor-P95, strict tie -> 0.

    Returns (pos, neg, gamma_milli, zero_milli).
    """
    vals = [_int(v, "milli") for v in values]
    if len(vals) != DIM:
        raise SuiteViolation("dim")
    ab = sorted(abs(v) for v in vals)
    cap = ab[min(DIM - 1, (95 * DIM) // 100)]
    total = sum(min(a, cap) for a in ab)
    pos = neg = 0
    for j, v in enumerate(vals):
        if 2 * abs(v) * DIM > total:
            if v > 0:
                pos |= 1 << j
            elif v < 0:
                neg |= 1 << j
    zero = DIM - (pos | neg).bit_count()
    return pos, neg, total // DIM, zero * 1000 // DIM


def masks(vec):
    if len(vec) != DIM:
        raise SuiteViolation("dim")
    pos = neg = 0
    for j, v in enumerate(vec):
        _int(v, "trit", -1, 1)
        if v == 1:
            pos |= 1 << j
        elif v == -1:
            neg |= 1 << j
    return pos, neg


def vec_of(pos, neg):
    _mask(pos, "pos"); _mask(neg, "neg")
    if pos & neg:
        raise SuiteViolation("overlap")
    return [1 if pos >> j & 1 else
            -1 if neg >> j & 1 else 0
            for j in range(DIM)]


def pack_masks(pos, neg, mode="gaia"):
    """Gaia I2_S internal; MS export-only labelled.

    gaia codes 0->00 +1->01 -1->10 LSB-first, so
    [0,1,-1,0] first byte 0x24. ms: -1->00 0->01
    +1->10, first byte 0x49.
    """
    _mask(pos, "pos"); _mask(neg, "neg")
    if pos & neg:
        raise SuiteViolation("overlap")
    if mode not in ("gaia", "ms"):
        raise SuiteViolation("mode")
    out = bytearray(16)
    for j in range(DIM):
        t = 1 if pos >> j & 1 else -1 if neg >> j & 1 else 0
        if mode == "gaia":
            code = 0 if t == 0 else 1 if t == 1 else 2
        else:
            code = 1 if t == 0 else 2 if t == 1 else 0
        out[j // 4] |= code << (2 * (j % 4))
    return bytes(out)


def unpack_masks(data, mode="gaia"):
    if mode not in ("gaia", "ms"):
        raise SuiteViolation("mode")
    if not isinstance(data, (bytes, bytearray)) \
            or len(data) != 16:
        raise SuiteViolation("packed16")
    pos = neg = 0
    for j in range(DIM):
        code = data[j // 4] >> (2 * (j % 4)) & 3
        if code == 3:
            raise SuiteViolation("code3")
        if mode == "gaia":
            t = 0 if code == 0 else 1 if code == 1 else -1
        else:
            t = 0 if code == 1 else 1 if code == 2 else -1
        if t == 1:
            pos |= 1 << j
        elif t == -1:
            neg |= 1 << j
    return pos, neg


def score_masks(pa, na, pb, nb):
    agree = ((pa & pb) | (na & nb)).bit_count()
    oppose = ((pa & nb) | (na & pb)).bit_count()
    onezero = ((pa | na) ^ (pb | nb)).bit_count()
    return 11 * (agree - oppose) - 9 * (onezero
                                         + 2 * oppose)


def classify(score):
    _int(score, "score")
    return 2 if score > GATE else 1 if score == GATE else 0


def plane_rows(cfg, samples, split_id):
    """6 plane entries; absent gamma=0, never zero row
    claimed measured. Entry: (plane, channel, pos,
    neg, gamma_milli, present_code)."""
    _split(split_id)
    rows = _steps(cfg, samples)
    series = (
        [r[0] for r in rows],
        [r[4] for r in rows],
        [r[5] * 1000 for r in rows],
        [r[3] for r in rows],
        [r[1] for r in rows],
        [r[2] for r in rows],
    )
    entries = []
    present_mask = 0
    for i, plane in enumerate(PLANES):
        pos, neg, gamma, _ = quantize64(
            bucket64(series[i]))
        present = 1 if gamma > 0 else 0
        if present:
            present_mask |= 1 << i
        else:
            pos = neg = 0
        entries.append((plane, CHANNELS[i], pos, neg,
                        gamma, present))
    return (split_id, present_mask, tuple(entries))


def _add_bits(counters, m):
    carry = m
    i = 0
    while carry:
        if i == len(counters):
            counters.append(0)
        counters[i], carry = counters[i] ^ carry, \
            counters[i] & carry
        i += 1


def _gt_bits(a, b):
    gt = 0
    eq = FULL
    for i in range(max(len(a), len(b)) - 1, -1, -1):
        ai = a[i] if i < len(a) else 0
        bi = b[i] if i < len(b) else 0
        gt |= eq & ai & ~bi
        eq &= ~(ai ^ bi)
    return gt & FULL


def fold_masks(prepared):
    pc, nc = [], []
    for _, _, pos, neg, _, present in prepared[2]:
        if present:
            _add_bits(pc, pos)
            _add_bits(nc, neg)
    return _gt_bits(pc, nc), _gt_bits(nc, pc)


def reflect(mask, axis):
    """Descartes reflect, dim64 = 4x4x4, j=x+4y+16z."""
    _mask(mask, "mask")
    if axis not in ("x", "y", "z"):
        raise SuiteViolation("axis")
    out = 0
    for j in range(DIM):
        if mask >> j & 1:
            x, y, z = j % 4, (j // 4) % 4, j // 16
            if axis == "x":
                x = 3 - x
            elif axis == "y":
                y = 3 - y
            else:
                z = 3 - z
            out |= 1 << (x + 4 * y + 16 * z)
    return out


def glass_folds(prepared):
    counts = [0, 0, 0]
    denom = 0
    for _, _, pos, neg, _, present in prepared[2]:
        if not present:
            continue
        for axis in ("x", "y", "z"):
            s = score_masks(pos, neg, reflect(pos, axis),
                            reflect(neg, axis))
            counts[classify(s)] += 1
            denom += 1
        s = score_masks(pos, neg, neg, pos)
        counts[classify(s)] += 1
        denom += 1
    return {"passed": counts[0], "photon": counts[1],
            "etched": counts[2], "denominator": denom,
            "analogue_only": True}


# --- desk207 descriptive consensus ---
def desk(samples, injectors=4,
         flow_milli_cc_min=550000, tank_milli_l=50000):
    """All 4 fuels, same samples, paper only.

    Trit vs gasoline used_milli_l, 0.5L deadband
    abstains; abstentions stay in denominator.
    """
    rows = []
    base = None
    for name, _, _, _ in FUELS:
        cfg = prepare(name, injectors,
                      flow_milli_cc_min, tank_milli_l)
        s = summary(cfg, samples)
        if base is None:
            base = s["used_milli_l"]
        d = s["used_milli_l"] - base
        trit = 1 if d > FUEL_DEADBAND_MILLI_L else \
            -1 if d < -FUEL_DEADBAND_MILLI_L else 0
        rows.append({"fuel": name,
                     "used_milli_l": s["used_milli_l"],
                     "delta_milli_l": d, "trit": trit,
                     "held": s["held"],
                     "peak_duty_milli":
                         s["peak_duty_milli"]})
    abstain = sum(1 for r in rows if r["trit"] == 0)
    return {"rows": rows, "denominator": len(rows),
            "abstain": abstain, "paper_only": True,
            "advice": False, "executed": False}


def score_outcomes(pairs):
    """(predicted_trit, actual_trit) hit/miss/abstain."""
    hit = miss = abstain = 0
    for p, a in pairs:
        _int(p, "pred", -1, 1)
        _int(a, "actual", -1, 1)
        if p == 0 or a == 0:
            abstain += 1
        elif p == a:
            hit += 1
        else:
            miss += 1
    return {"hit": hit, "miss": miss,
            "abstain": abstain,
            "denominator": hit + miss + abstain}


# --- desktop216 telemetry / rails / pipes ---
def telemetry(prepared):
    entries = [e for e in prepared[2] if e[5]]
    trits = sum((e[2] | e[3]).bit_count()
                for e in entries)
    denom = DIM * len(entries)
    return {"planes_present": len(entries),
            "present_mask": prepared[1],
            "trits": trits,
            "zero_milli": (1000 * (denom - trits) // denom
                           if denom else 1000),
            "packed_bytes": 16 * len(entries),
            "float_bytes": 0, "embed_mode": "tied",
            "gamma_scope": "per_channel",
            "weights_absent": True,
            "active_pin": "JuniorDrive17",
            "close_formula_id":
                "sha256(canon-json-sort-keys)/1"}


def rail(name):
    if name not in RAILS:
        raise SuiteViolation("rail_strand_qualified")
    return {"rail": name, "on": True,
            "read_only": True}


def pipes(summ, folds, desk_out):
    def chip(name, e, p, pa, h):
        return {"pipe": name, "etched": e, "photon": p,
                "passed": pa, "held": h,
                "denominator": e + p + pa + h}
    return [
        chip("dyno", summ["etched"], summ["photon"],
             summ["passed"], summ["held"]),
        chip("fuel", summ["etched"], summ["photon"],
             summ["passed"], summ["held"]),
        chip("inference", folds["etched"],
             folds["photon"], folds["passed"], 0),
        chip("ledger", 0, 0, 0, 0),
        chip("desktop", 0, 0, 0, 0),
        chip("desk", desk_out["denominator"]
             - desk_out["abstain"], 0,
             desk_out["abstain"], 0),
    ]


def probe(name):
    if name not in PROBES:
        raise SuiteViolation("probe")
    return {"probe": name, "state": "skip_absent",
            "parity_required": True,
            "native_wired": False,
            "watts_measured": False}


# --- quant226 close-linked ledger ---
def quant_ledger(cfg, samples, split_id,
                 prev_close="0" * 64):
    prepared = plane_rows(cfg, samples, split_id)
    records = []
    prev = prev_close
    for plane, channel, pos, neg, gamma, present \
            in prepared[2]:
        body = {"schema": "quant-ledger/1",
                "source": SCHEMA, "fuel": cfg[0],
                "plane": plane, "channel": channel,
                "split_id": split_id,
                "present": bool(present),
                "gamma_milli": gamma,
                "gamma_scope": "per_channel",
                "embed_mode": "tied",
                "pos_mask": pos, "neg_mask": neg,
                "packed_hex": (pack_masks(pos, neg).hex()
                               if present else None),
                "packed_ms_hex":
                    (pack_masks(pos, neg, "ms").hex()
                     if present else None),
                "trit_bytes": 16 if present else 0,
                "float_bytes": 0,
                "flag_mask": FLAG_MASK,
                "junior_svd": 0, "train": False,
                "weights_absent": True,
                "prev_close": prev}
        body["close_256"] = seal(body)
        body["close"] = body["close_256"][:16]
        prev = body["close_256"]
        records.append(body)
    return records


def verify_ledger(records):
    prev = None
    for rec in records:
        if rec.get("flag_mask") != 0 \
                or rec.get("junior_svd") != 0:
            return False
        if prev is not None \
                and rec.get("prev_close") != prev:
            return False
        body = {k: v for k, v in rec.items()
                if k not in ("close", "close_256")}
        if seal(body) != rec.get("close_256"):
            return False
        prev = rec["close_256"]
    return True


# --- inference record, pore candidate ---
def infer(cfg, samples, query, split_id,
          overrides=None, prev_close=""):
    dials = resolve_vars(overrides)
    prepared = plane_rows(cfg, samples, split_id)
    qp, qn = masks(query)
    summ = summary(cfg, samples)
    scored = []
    for i, e in enumerate(prepared[2]):
        if e[5]:
            scored.append((score_masks(qp, qn, e[2], e[3]),
                           i, e))
    scored.sort(key=lambda t: (t[0], t[1]))
    if scored:
        best, idx, entry = scored[-1]
        second = scored[-2][0] if len(scored) > 1 \
            else GATE - 1
    else:
        best, idx, entry, second = GATE - 1, -1, None, GATE - 1
    margin = best - second
    fp, fn = fold_masks(prepared)
    fold_score = score_masks(qp, qn, fp, fn)
    vote = 0
    if prepared[1].bit_count() >= dials["present_min"]:
        vote |= 1
    if best > GATE:
        vote |= 2
    if margin >= dials["margin_thr"]:
        vote |= 4
    if fold_score > GATE:
        vote |= 8
    if summ["held"] == 0:
        vote |= 16
    if entry is not None and entry[4] > 0:
        vote |= 32
    if vote == VOTE_ALL:
        decision = 2
    elif best == GATE or margin == 0:
        decision = 1
    elif best < GATE:
        decision = 0
    else:
        decision = 3
    folds = glass_folds(prepared)
    desk_out = desk(samples, cfg[4], cfg[5], cfg[6])
    body = {
        "schema": "juniorllm-inference-run/1",
        "source": SCHEMA, "fuel": cfg[0],
        "custom_mask": cfg[7],
        "split_id": split_id,
        "plane": PLANES[idx] if idx >= 0 else None,
        "channel": entry[1] if entry else None,
        "decision": DECISIONS[decision],
        "score": best, "margin": margin,
        "gate": GATE, "horizon_mz": HORIZON_MZ,
        "fold_score": fold_score,
        "vote_mask": vote,
        "votes": {n: bool(vote >> i & 1)
                  for i, n in enumerate(VOTE_NAMES)},
        "allow": vote == VOTE_ALL,
        "present_mask": prepared[1],
        "pos_mask": entry[2] if entry else 0,
        "neg_mask": entry[3] if entry else 0,
        "packed_hex": (pack_masks(entry[2],
                                  entry[3]).hex()
                       if entry else None),
        "packed_ms_hex": (pack_masks(entry[2], entry[3],
                                     "ms").hex()
                          if entry else None),
        "summary": summ,
        "glass_folds": folds,
        "desk": desk_out,
        "telemetry": telemetry(prepared),
        "rails": [rail(r) for r in RAILS],
        "pipes": pipes(summ, folds, desk_out),
        "probe": [probe(p) for p in PROBES],
        "variables": dials, "sealed": dict(SEALED),
        "flags": {n: False for n in FLAG_NAMES},
        "flag_mask": FLAG_MASK,
        "junior_svd": 0, "train": False,
        "weights_absent": True,
        "synthetic": True,
        "prev_close": prev_close,
    }
    body["close_256"] = seal(body)
    body["close"] = body["close_256"][:16]
    return body


def verify(rec):
    if rec.get("flag_mask") != 0 \
            or rec.get("junior_svd") != 0:
        return False
    body = {k: v for k, v in rec.items()
            if k not in ("close", "close_256")}
    return seal(body) == rec.get("close_256") \
        and rec.get("close") == rec["close_256"][:16]


def audit():
    """Capability table: surface, source, state."""
    rows = (
        ("fuel_core", "fuel236", "cloned_parity"),
        ("plane_rows", "plane217/align218", "live_shape"),
        ("mask_scorer", "mask232", "live_shape"),
        ("glass_folds", "glass219", "analogue"),
        ("quant_ledger", "quant226", "live_shape"),
        ("desk", "desk207", "paper_only"),
        ("telemetry_rails_pipes", "desktop216",
         "live_shape"),
        ("variables_pore", "pulse229/231", "candidate"),
        ("probe", "edge210", "skip_absent"),
        ("lean", "lean233", "codified"),
        ("pore_wiring", "align218", "not_wired"),
        ("native_watts", "edge210", "unproven"),
    )
    return [{"surface": a, "source": b, "state": c}
            for a, b, c in rows]


def status():
    return {"schema": SCHEMA, "slot": 17,
            "repo": "JuniorDrive",
            "registry": "28/22", "goldend_slot": 28,
            "roadmap_done": 0,
            "roadmap_total": len(ROADMAP),
            "weights_absent": True, "train": False,
            "junior_svd": 0, "flag_mask": FLAG_MASK}


def bench(n=400):
    cfg = prepare()
    samples = [(2000 + (i % 40) * 125,
                180000 + (i % 25) * 4000,
                900 + (i % 16) * 10,
                280 + (i % 7) * 10, 100)
               for i in range(n)]
    prepared = plane_rows(cfg, samples, "bench237")
    fp, fn = fold_masks(prepared)
    rec = infer(cfg, samples, vec_of(fp, fn),
                "bench237")
    ledger = quant_ledger(cfg, samples, "bench237")
    return {"n": n, "decision": rec["decision"],
            "plane": rec["plane"],
            "score": rec["score"],
            "margin": rec["margin"],
            "vote_mask": rec["vote_mask"],
            "present_mask": rec["present_mask"],
            "used_milli_l":
                rec["summary"]["used_milli_l"],
            "peak_milli_kw":
                rec["summary"]["peak_milli_kw"],
            "peak_duty_milli":
                rec["summary"]["peak_duty_milli"],
            "glass_denominator":
                rec["glass_folds"]["denominator"],
            "desk_denominator":
                rec["desk"]["denominator"],
            "desk_abstain": rec["desk"]["abstain"],
            "ledger_records": len(ledger),
            "ledger_ok": verify_ledger(ledger),
            "chain_ok": verify(rec),
            "close": rec["close"], "synthetic": True}


if __name__ == "__main__":
    print(json.dumps(bench(), sort_keys=True))
