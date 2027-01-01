# SPDX-License-Identifier: MIT
"""Dyno / tuner / ECU for JuniorDrive. Stdlib, no I/O.

Cloud 2027-01-01: people need it in JuniorDrive, not
VanBuild-only. Source set lives in Drive (DYNO/TUNER docs,
dyno.py, ecu obd teeny) -- not bundled, not fetched here.
This is the public, end-user slice: read-only OBD-II PID
decode, dyno-run scoring, tuner-profile comparison, and a
close-linked run ledger. Descriptive only.

Hard bound: no ECU write, no flash, no actuation, ever in
this module. ecu_write=false, flash=false, actuate=false
sealed; a profile claiming a write is refused, not trimmed.
Operator hardware (OBD adapter / Teensy / dyno) is theirs;
hardware_present=false in recorded inventory. Integer
milli units only, no float in seals, no wall clock.
Trit delta vs baseline with deadband abstain; magnitude
milli outside trit. JUNIOR_SVD=0.
"""
import hashlib
import json

FLAGS = {"fetch": False, "socket": False, "train": False,
         "model_pull": False, "actuate": False,
         "ecu_write": False, "flash": False,
         "hardware_present": False}
JUNIOR_SVD = 0
DEADBAND_MILLI_KW = 500  # 0.5 kW: inside = abstain, no call
VOTES = ("v1_read_only", "v2_no_flash", "v3_int_milli",
         "v4_deadband_abstain", "v5_ledger_linked",
         "v6_operator_hardware")


def _byte(v, name):
    if not isinstance(v, int) or isinstance(v, bool) \
            or not 0 <= v <= 255:
        raise ValueError(name + " byte 0..255")
    return v


def obd(pid, data):
    """Decode one OBD-II mode-01 PID. Returns milli units.

    Standard formulas, integer-exact: rpm ((A*256)+B)/4,
    speed A km/h, coolant/intake A-40 C, throttle
    A*100/255 %, MAP A kPa. Unknown PID refused.
    """
    if not isinstance(data, (list, tuple)) or not data:
        raise ValueError("data non-empty bytes")
    a = _byte(data[0], "A")
    if pid == 0x0C:  # rpm
        if len(data) < 2:
            raise ValueError("rpm needs A,B")
        return {"pid": pid, "rpm_milli":
                (a * 256 + _byte(data[1], "B")) * 250}
    if pid == 0x0D:
        return {"pid": pid, "speed_milli_kmh": a * 1000}
    if pid == 0x05:
        return {"pid": pid, "coolant_milli_c": (a - 40) * 1000}
    if pid == 0x0F:
        return {"pid": pid, "intake_milli_c": (a - 40) * 1000}
    if pid == 0x11:
        return {"pid": pid, "throttle_milli_pct":
                a * 100000 // 255}
    if pid == 0x0B:
        return {"pid": pid, "map_milli_kpa": a * 1000}
    raise ValueError("unknown pid %r" % (pid,))


def power_milli_kw(rpm, torque_milli_nm):
    """P = torque x omega, integer milli-kW (= watts)."""
    if not isinstance(rpm, int) or rpm < 0:
        raise ValueError("rpm non-negative int")
    if not isinstance(torque_milli_nm, int) \
            or torque_milli_nm < 0:
        raise ValueError("torque_milli_nm non-negative int")
    return torque_milli_nm * rpm * 10472 // 100000000


def run(samples):
    """Dyno run: [(rpm, torque_milli_nm)] -> scored record.

    Peak power/torque with rpm at peak, sample count.
    Empty or non-int refused. Synthetic labelled by caller.
    """
    if not samples:
        raise ValueError("samples non-empty")
    pts = []
    for rpm, tq in samples:
        pts.append((rpm, tq, power_milli_kw(rpm, tq)))
    peak_p = max(pts, key=lambda p: p[2])
    peak_t = max(pts, key=lambda p: p[1])
    return {"n": len(pts),
            "peak_milli_kw": peak_p[2], "peak_kw_rpm": peak_p[0],
            "peak_torque_milli_nm": peak_t[1],
            "peak_tq_rpm": peak_t[0]}


def delta_trit(base_milli_kw, new_milli_kw):
    """Trit gain call: +1 gain, -1 loss, 0 deadband abstain."""
    d = new_milli_kw - base_milli_kw
    if d > DEADBAND_MILLI_KW:
        return 1
    if d < -DEADBAND_MILLI_KW:
        return -1
    return 0


def profile(name, samples, write=False):
    """Tuner profile = named run. Write-claiming refused."""
    if write:
        raise ValueError("ecu_write=false: profile refused")
    if not name or not isinstance(name, str):
        raise ValueError("name non-empty str")
    rec = run(samples)
    rec["name"] = name
    rec["write"] = False
    return rec


def compare(base, new):
    """Descriptive profile compare. No recommendation call
    inside deadband; abstain is a valid result."""
    d = new["peak_milli_kw"] - base["peak_milli_kw"]
    return {"base": base["name"], "new": new["name"],
            "delta_milli_kw": d,
            "trit": delta_trit(base["peak_milli_kw"],
                               new["peak_milli_kw"])}


def pore(read_only=True, no_flash=True, int_milli=True,
         deadband=True, ledger=True, operator_hw=True):
    """Flagstaff-style 6-vote AND. Deny = held, no record."""
    votes = dict(zip(VOTES, (read_only, no_flash, int_milli,
                             deadband, ledger, operator_hw)))
    return {"allow": all(votes.values()), "votes": votes}


def _close(prev, rec):
    body = json.dumps([prev, rec], sort_keys=True,
                      separators=(",", ":")).encode()
    return hashlib.sha256(body).hexdigest()


def ledger(records):
    """Close-linked run ledger. Tamper breaks verify()."""
    out, prev = [], "0" * 64
    for rec in records:
        if "wall" in rec or "time" in rec:
            raise ValueError("no wall clock in seals")
        close = _close(prev, rec)
        out.append({"rec": rec, "prev": prev, "close": close})
        prev = close
    return out


def verify(chain):
    prev = "0" * 64
    for link in chain:
        if link["prev"] != prev:
            return False
        if link["close"] != _close(prev, link["rec"]):
            return False
        prev = link["close"]
    return True


def bench():
    """Synthetic labelled bench, deterministic."""
    base_s = [(2000 + 500 * i, 180000 + 8000 * i)
              for i in range(9)]
    new_s = [(2000 + 500 * i, 185000 + 9000 * i)
             for i in range(9)]
    base = profile("base", base_s)
    new = profile("tuned", new_s)
    cmp_ = compare(base, new)
    chain = ledger([base, new, cmp_])
    return {"base_peak_milli_kw": base["peak_milli_kw"],
            "new_peak_milli_kw": new["peak_milli_kw"],
            "delta_milli_kw": cmp_["delta_milli_kw"],
            "trit": cmp_["trit"], "chain_ok": verify(chain),
            "close": chain[-1]["close"][:16],
            "synthetic": True}


if __name__ == "__main__":
    print(json.dumps(bench(), sort_keys=True))
