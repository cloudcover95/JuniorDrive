# SPDX-License-Identifier: MIT
"""ion238 - ionizers expanded for JuniorDrive fuel.

Cloud 2027-01-01: expand fuel237 suite for
ionizers. Standalone, no sibling import, research
suite dense like suite237:

- kinds: corona_needle, bipolar, plasma_corona,
  electrostatic, ion_sense (sensor only, generates
  nothing). Onset field + ozone coef per kind are
  labelled approximations, operator override via
  custom_mask, never a calibrated claim.
- model int milli: field kV/mm, density-scaled
  onset (Peek-style approx), saturating ion_milli,
  residence + rational decay survival, dose,
  ozone proxy milli-ppm (uncalibrated), parasitic
  power_mw. Benefit claim sealed 0: intake/fuel
  ionizer economy gain is unproven here, net is
  parasitic draw only until operator dyno data
  with abstention denominators says otherwise.
- bounds: ozone over candidate bound, power over
  45W envelope, or field over density-scaled
  breakdown approx -> held, never trimmed.
  Below onset -> passed (no ionization claimed).
- plane217/align218 6 planes x dim64, channels
  os=field vault=power notes=dose media=ozone
  cad=residence stock=net, present_mask absent
  null, junior_absmean Winsor-P95, split_id.
- mask232 popcount scorer 11dot-9ham gate-320
  tie photon-held, Gaia I2_S 0x24 internal, MS
  0x49 export-only, bit-sliced fold, glass219
  reflect/invert folds analogue, quant226 ledger
  float_bytes=0, desk207 kind consensus paper
  only abstentions in denominator, desktop216
  telemetry/MCE rails/pipes, pulse229 variables
  sealed vs candidate + vote_mask pore deny=held
  candidate not wired, juniorllm-inference-run/1
  record, edge210 probe skip_absent, lean233
  int milli float/bool refused seal once.

Descriptive sim only. hv_enable/actuate/ecu_write/
flash/advice/train false sealed, JUNIOR_SVD=0,
weights/hardware absent, watts unmeasured,
goldend slot28 consumed never forked, registry
28/22, JuniorDrive slot17. MIT, stdlib, pure,
no I/O. Copy anywhere:
  python3 ion.py
  python3 -m unittest test_ion
AS IS, not responsible; see docs/ION.md. High
voltage hardware is operator domain, interlocked
and measured, never enabled by this module.
"""
from __future__ import annotations
import hashlib, json

SCHEMA = "drive-ion/1"
DIM = 64
GATE = -320
HORIZON_MZ = 2000
JUNIOR_SVD = 0
PLANES = ("os", "vault", "notes", "media", "cad",
          "stock")
CHANNELS = ("field_milli_kv_mm", "power_mw",
            "dose_milli", "ozone_milli_ppm",
            "residence_ms", "net_milli_kw")
FULL = (1 << DIM) - 1
FLAG_NAMES = ("actuate", "advice", "ecu_write",
              "executed", "fetch", "flash",
              "hardware_present", "hv_enable",
              "model_pull", "socket", "train")
FLAG_MASK = 0
VOTE_NAMES = ("present_min", "best_etched",
              "margin_ok", "fold_etched",
              "ozone_bounded", "gamma_present")
VOTE_ALL = (1 << len(VOTE_NAMES)) - 1
DECISIONS = ("passed", "photon", "etched", "held")
# kind, onset milli-kV/mm, ozone coef, sense_only
KINDS = (
    ("corona_needle", 2500, 900, 0),
    ("bipolar", 1800, 250, 0),
    ("plasma_corona", 3000, 1400, 0),
    ("electrostatic", 1200, 400, 0),
    ("ion_sense", 0, 0, 1),
)
BREAKDOWN_MILLI_KV_MM = 3000
POWER_ENVELOPE_MW = 45000
OZONE_TIGHT_MILLI_PPM = 50
OZONE_BOUND_MILLI_PPM = 100
DOSE_DEADBAND_MILLI = 50
PROBES = ("mlx", "metal", "neon", "c11")
RAILS = ("mce:temporals", "mce:actives")
PIPES = ("dyno", "ion", "inference", "ledger",
         "desktop", "desk")
SEALED = {"gate": GATE, "horizon_mz": HORIZON_MZ,
          "scorer": "11dot-9ham", "train": False,
          "hv_enable": False, "actuate": False,
          "ecu_write": False, "flash": False,
          "advice": False, "benefit_claim_milli": 0,
          "junior_svd": 0, "embed_mode": "tied",
          "gamma_scope": "per_channel"}
CANDIDATE = {"margin_thr": 40, "present_min": 3,
             "ozone_bound_milli_ppm":
                 OZONE_BOUND_MILLI_PPM}
ROADMAP = (
    ("operator_data", "dyno A/B abstention denom"),
    ("ozone_cal", "ozone sensor calibrated"),
    ("sense_hw", "ion-sense hardware mounted"),
    ("hv_interlock", "HV interlock proven"),
    ("c11_scorer", "C11 popcount parity+probe"),
    ("watts", "M4 watts measured labelled"),
    ("ui_tab", "desktop one-tab wired live"),
    ("release", "explicit release cut"),
)


class IonViolation(RuntimeError):
    pass


def _int(v, n, lo=None, hi=None):
    if isinstance(v, bool) or not isinstance(v, int):
        raise IonViolation(n)
    if lo is not None and v < lo:
        raise IonViolation(n)
    if hi is not None and v > hi:
        raise IonViolation(n)
    return v


def _mask(v, n):
    _int(v, n, 0, FULL)
    return v


def _split(s):
    if not isinstance(s, str) or not s:
        raise IonViolation("split_id")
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
            raise IonViolation("overrides")
        for k, v in overrides.items():
            if k in SEALED:
                raise IonViolation("sealed:" + k)
            if k not in CANDIDATE:
                raise IonViolation("unknown:" + str(k))
            out[k] = _int(v, k, 0, 100000)
    return out


# --- ionizer core, int milli ---
def prepare(kind="corona_needle", gap_milli_mm=10000,
            volume_milli_l=2000, tau_ms=100,
            onset_milli_kv_mm=None, ozone_coef=None):
    row = None
    for r in KINDS:
        if r[0] == kind:
            row = r
            break
    if row is None:
        raise IonViolation("kind")
    custom = 0
    onset, coef = row[1], row[2]
    if onset_milli_kv_mm is not None:
        onset = _int(onset_milli_kv_mm,
                     "onset_milli_kv_mm", 0, 10000)
        custom |= 1
    if ozone_coef is not None:
        coef = _int(ozone_coef, "ozone_coef", 0, 10000)
        custom |= 2
    return (kind, onset, coef, row[3],
            _int(gap_milli_mm, "gap_milli_mm", 100),
            _int(volume_milli_l, "volume_milli_l", 1),
            _int(tau_ms, "tau_ms", 1), custom)


def field_milli_kv_mm(cfg, voltage_milli_kv):
    _int(voltage_milli_kv, "voltage_milli_kv", 0)
    return voltage_milli_kv * 1000 // cfg[4]


def step(cfg, voltage_milli_kv, current_ua,
         flow_milli_l_s, pressure_milli_kpa, dt_ms,
         ozone_bound_milli_ppm=OZONE_BOUND_MILLI_PPM):
    """Int tuple: field, power_mw, dose, ozone,
    residence, net_milli_kw, code, ion_milli.

    code 0 passed below onset / sense only,
    1 photon tight ozone, 2 etched in bounds,
    3 held ozone/power/breakdown bound exceeded.
    """
    _int(current_ua, "current_ua", 0)
    _int(flow_milli_l_s, "flow_milli_l_s", 1)
    _int(pressure_milli_kpa, "pressure_milli_kpa", 1)
    _int(dt_ms, "dt_ms", 0)
    _int(ozone_bound_milli_ppm,
         "ozone_bound_milli_ppm", 0)
    field = field_milli_kv_mm(cfg, voltage_milli_kv)
    density = pressure_milli_kpa * 1000 // 101325
    onset = cfg[1] * density // 1000
    power_mw = voltage_milli_kv * current_ua // 1000
    residence = cfg[5] * 1000 // flow_milli_l_s
    if cfg[3] or onset == 0 or field <= onset:
        ion = 0
    else:
        excess = field - onset
        ion = excess * 1000 // (excess + onset)
    survival = 1000 * cfg[6] // (cfg[6] + residence)
    dose = ion * survival // 1000
    ozone = power_mw * cfg[2] // flow_milli_l_s
    net = -(power_mw // 1000)
    breakdown = BREAKDOWN_MILLI_KV_MM * density // 1000
    if ozone > ozone_bound_milli_ppm \
            or power_mw > POWER_ENVELOPE_MW \
            or field > breakdown:
        code = 3
    elif ion == 0:
        code = 0
    elif ozone > OZONE_TIGHT_MILLI_PPM:
        code = 1
    else:
        code = 2
    return (field, power_mw, dose, ozone, residence,
            net, code, ion)


def _steps(cfg, samples, bound=OZONE_BOUND_MILLI_PPM):
    if not samples:
        raise IonViolation("samples")
    out = []
    for s in samples:
        if not isinstance(s, (list, tuple)) \
                or len(s) != 5:
            raise IonViolation("sample5")
        out.append(step(cfg, s[0], s[1], s[2], s[3],
                        s[4], bound))
    return out


def summary(cfg, samples,
            bound=OZONE_BOUND_MILLI_PPM):
    """Screening path, close=None, not a record."""
    rows = _steps(cfg, samples, bound)
    counts = [0, 0, 0, 0]
    peak_power = peak_ozone = peak_dose = 0
    total_dt = dose_ms = 0
    for s, r in zip(samples, rows):
        counts[r[6]] += 1
        total_dt += s[4]
        dose_ms += r[2] * s[4]
        peak_power = max(peak_power, r[1])
        peak_ozone = max(peak_ozone, r[3])
        peak_dose = max(peak_dose, r[2])
    return {"schema": SCHEMA, "kind": cfg[0],
            "sense_only": bool(cfg[3]),
            "n": len(rows), "passed": counts[0],
            "photon": counts[1], "etched": counts[2],
            "held": counts[3],
            "denominator": len(rows),
            "peak_power_mw": peak_power,
            "peak_ozone_milli_ppm": peak_ozone,
            "peak_dose_milli": peak_dose,
            "mean_dose_milli":
                dose_ms // total_dt if total_dt else 0,
            "benefit_claim_milli": 0,
            "close": None, "record": False}


# --- plane rows: bucket64 + junior_absmean ---
def bucket64(values):
    vals = [_int(v, "milli") for v in values]
    if not vals:
        raise IonViolation("values")
    n = len(vals)
    out = []
    for j in range(DIM):
        lo = j * n // DIM
        hi = max(lo + 1, (j + 1) * n // DIM)
        seg = vals[lo:min(hi, n)] or [vals[-1]]
        out.append(sum(seg) // len(seg))
    return out


def quantize64(values):
    """junior_absmean Winsor-P95, strict tie -> 0."""
    vals = [_int(v, "milli") for v in values]
    if len(vals) != DIM:
        raise IonViolation("dim")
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
        raise IonViolation("dim")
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
        raise IonViolation("overlap")
    return [1 if pos >> j & 1 else
            -1 if neg >> j & 1 else 0
            for j in range(DIM)]


def pack_masks(pos, neg, mode="gaia"):
    """Gaia I2_S internal 0x24; MS export 0x49."""
    _mask(pos, "pos"); _mask(neg, "neg")
    if pos & neg:
        raise IonViolation("overlap")
    if mode not in ("gaia", "ms"):
        raise IonViolation("mode")
    out = bytearray(16)
    for j in range(DIM):
        t = 1 if pos >> j & 1 else -1 if neg >> j & 1 \
            else 0
        if mode == "gaia":
            code = 0 if t == 0 else 1 if t == 1 else 2
        else:
            code = 1 if t == 0 else 2 if t == 1 else 0
        out[j // 4] |= code << (2 * (j % 4))
    return bytes(out)


def unpack_masks(data, mode="gaia"):
    if mode not in ("gaia", "ms"):
        raise IonViolation("mode")
    if not isinstance(data, (bytes, bytearray)) \
            or len(data) != 16:
        raise IonViolation("packed16")
    pos = neg = 0
    for j in range(DIM):
        code = data[j // 4] >> (2 * (j % 4)) & 3
        if code == 3:
            raise IonViolation("code3")
        if mode == "gaia":
            t = 0 if code == 0 else 1 if code == 1 \
                else -1
        else:
            t = 0 if code == 1 else 1 if code == 2 \
                else -1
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
    return 2 if score > GATE else \
        1 if score == GATE else 0


def plane_rows(cfg, samples, split_id):
    _split(split_id)
    rows = _steps(cfg, samples)
    series = tuple([r[i] for r in rows]
                   for i in range(6))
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
    _mask(mask, "mask")
    if axis not in ("x", "y", "z"):
        raise IonViolation("axis")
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
            s = score_masks(pos, neg,
                            reflect(pos, axis),
                            reflect(neg, axis))
            counts[classify(s)] += 1
            denom += 1
        counts[classify(score_masks(pos, neg, neg,
                                    pos))] += 1
        denom += 1
    return {"passed": counts[0], "photon": counts[1],
            "etched": counts[2], "denominator": denom,
            "analogue_only": True}


# --- desk207 descriptive consensus ---
def desk(samples, gap_milli_mm=10000,
         volume_milli_l=2000, tau_ms=100):
    """All 5 kinds, same samples, paper only.

    Trit vs corona_needle mean dose, deadband
    abstains; abstentions stay in denominator.
    Benefit claim 0 for every kind.
    """
    rows = []
    base = None
    for name, _, _, _ in KINDS:
        cfg = prepare(name, gap_milli_mm,
                      volume_milli_l, tau_ms)
        s = summary(cfg, samples)
        if base is None:
            base = s["mean_dose_milli"]
        d = s["mean_dose_milli"] - base
        trit = 1 if d > DOSE_DEADBAND_MILLI else \
            -1 if d < -DOSE_DEADBAND_MILLI else 0
        rows.append({"kind": name,
                     "mean_dose_milli":
                         s["mean_dose_milli"],
                     "delta_dose_milli": d,
                     "trit": trit, "held": s["held"],
                     "peak_ozone_milli_ppm":
                         s["peak_ozone_milli_ppm"],
                     "benefit_claim_milli": 0})
    abstain = sum(1 for r in rows if r["trit"] == 0)
    return {"rows": rows, "denominator": len(rows),
            "abstain": abstain, "paper_only": True,
            "advice": False, "executed": False}


def score_outcomes(pairs):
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
            "zero_milli": (1000 * (denom - trits)
                           // denom if denom else 1000),
            "packed_bytes": 16 * len(entries),
            "float_bytes": 0, "embed_mode": "tied",
            "gamma_scope": "per_channel",
            "weights_absent": True,
            "active_pin": "JuniorDrive17",
            "close_formula_id":
                "sha256(canon-json-sort-keys)/1"}


def rail(name):
    if name not in RAILS:
        raise IonViolation("rail_strand_qualified")
    return {"rail": name, "on": True,
            "read_only": True}


def pipes(summ, folds, desk_out):
    def chip(name, e, p, pa, h):
        return {"pipe": name, "etched": e,
                "photon": p, "passed": pa, "held": h,
                "denominator": e + p + pa + h}
    return [
        chip("dyno", summ["etched"], summ["photon"],
             summ["passed"], summ["held"]),
        chip("ion", summ["etched"], summ["photon"],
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
        raise IonViolation("probe")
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
                "source": SCHEMA, "kind": cfg[0],
                "plane": plane, "channel": channel,
                "split_id": split_id,
                "present": bool(present),
                "gamma_milli": gamma,
                "gamma_scope": "per_channel",
                "embed_mode": "tied",
                "pos_mask": pos, "neg_mask": neg,
                "packed_hex": (pack_masks(pos, neg)
                               .hex() if present
                               else None),
                "packed_ms_hex": (pack_masks(pos, neg,
                                             "ms").hex()
                                  if present
                                  else None),
                "trit_bytes": 16 if present else 0,
                "float_bytes": 0,
                "benefit_claim_milli": 0,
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
    summ = summary(cfg, samples,
                   dials["ozone_bound_milli_ppm"])
    scored = []
    for i, e in enumerate(prepared[2]):
        if e[5]:
            scored.append((score_masks(qp, qn, e[2],
                                       e[3]), i, e))
    scored.sort(key=lambda t: (t[0], t[1]))
    if scored:
        best, idx, entry = scored[-1]
        second = scored[-2][0] if len(scored) > 1 \
            else GATE - 1
    else:
        best, idx, entry, second = GATE - 1, -1, \
            None, GATE - 1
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
        "source": SCHEMA, "kind": cfg[0],
        "sense_only": bool(cfg[3]),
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
        "packed_hex": (pack_masks(entry[2], entry[3])
                       .hex() if entry else None),
        "packed_ms_hex": (pack_masks(entry[2],
                                     entry[3], "ms")
                          .hex() if entry else None),
        "summary": summ,
        "glass_folds": folds,
        "desk": desk_out,
        "telemetry": telemetry(prepared),
        "rails": [rail(r) for r in RAILS],
        "pipes": pipes(summ, folds, desk_out),
        "probe": [probe(p) for p in PROBES],
        "variables": dials, "sealed": dict(SEALED),
        "benefit_claim_milli": 0,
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
    rows = (
        ("ion_core", "ion238", "new"),
        ("fuel_suite", "fuel237", "consumed_shape"),
        ("plane_rows", "plane217/align218",
         "live_shape"),
        ("mask_scorer", "mask232", "live_shape"),
        ("glass_folds", "glass219", "analogue"),
        ("quant_ledger", "quant226", "live_shape"),
        ("desk", "desk207", "paper_only"),
        ("telemetry_rails_pipes", "desktop216",
         "live_shape"),
        ("variables_pore", "pulse229/231",
         "candidate"),
        ("probe", "edge210", "skip_absent"),
        ("lean", "lean233", "codified"),
        ("benefit_claim", "ion238", "sealed_zero"),
        ("hv_wiring", "ion238", "not_wired"),
        ("native_watts", "edge210", "unproven"),
    )
    return [{"surface": a, "source": b, "state": c}
            for a, b, c in rows]


def status():
    return {"schema": SCHEMA, "slot": 17,
            "repo": "JuniorDrive",
            "registry": "28/22", "goldend_slot": 28,
            "kinds": [k[0] for k in KINDS],
            "roadmap_done": 0,
            "roadmap_total": len(ROADMAP),
            "benefit_claim_milli": 0,
            "weights_absent": True, "train": False,
            "junior_svd": 0, "flag_mask": FLAG_MASK}


def bench(n=400):
    cfg = prepare(gap_milli_mm=5000)
    samples = [(4000 + (i % 40) * 400,
                50 + (i % 25) * 20,
                20000 + (i % 16) * 5000,
                90000 + (i % 7) * 3000, 100)
               for i in range(n)]
    prepared = plane_rows(cfg, samples, "bench238")
    fp, fn = fold_masks(prepared)
    rec = infer(cfg, samples, vec_of(fp, fn),
                "bench238")
    ledger = quant_ledger(cfg, samples, "bench238")
    return {"n": n, "decision": rec["decision"],
            "plane": rec["plane"],
            "score": rec["score"],
            "margin": rec["margin"],
            "vote_mask": rec["vote_mask"],
            "present_mask": rec["present_mask"],
            "passed": rec["summary"]["passed"],
            "photon": rec["summary"]["photon"],
            "etched": rec["summary"]["etched"],
            "held": rec["summary"]["held"],
            "peak_power_mw":
                rec["summary"]["peak_power_mw"],
            "peak_ozone_milli_ppm":
                rec["summary"]["peak_ozone_milli_ppm"],
            "peak_dose_milli":
                rec["summary"]["peak_dose_milli"],
            "mean_dose_milli":
                rec["summary"]["mean_dose_milli"],
            "glass_denominator":
                rec["glass_folds"]["denominator"],
            "desk_denominator":
                rec["desk"]["denominator"],
            "desk_abstain": rec["desk"]["abstain"],
            "ledger_records": len(ledger),
            "ledger_ok": verify_ledger(ledger),
            "chain_ok": verify(rec),
            "benefit_claim_milli": 0,
            "close": rec["close"], "synthetic": True}


if __name__ == "__main__":
    print(json.dumps(bench(), sort_keys=True))
