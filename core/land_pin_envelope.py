#!/usr/bin/env python3
# Protocol: goldend-osai-omega/1
"""Land-pin compute envelope for JuniorDrive (additive, user-space only).

JuniorDrive is a land-side registry pin (JuniorHome kernel/bench/registry_landsea.py).
Envelope for land: L0 stdlib default, L1 numpy optional, c_kernel False.
The C11/NEON kernel lives in goldend only; Land and Sea are not C kernels.

This module places the pin, then actually runs the repo's own kinematic core
(core.trit_kinematic.ingest_scan) on L0 and, when placed on L1, a numpy
Winsor-P95 / I2_S pack of the same scans. L1 output is used only when it
matches L0 exactly; otherwise the pin falls back to L0.

No network, no model pull, no HID, no compiled code. Watts are not measured.
"""
from __future__ import annotations

import hashlib
import json
import math
import platform
import random
import sys
import time
from pathlib import Path
from typing import Any, Callable, Sequence

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from core import trit_kinematic as tk  # noqa: E402  (existing repo module, unmodified)

REPO = "JuniorDrive"
DOMAIN = "land"
PROTOCOL = "goldend-osai-omega/1"
RATE = 0.05
BIND = "127.0.0.1"
DEFAULT_LAYER = "L0"
OPTIONAL_LAYERS = ("L1",)
LAYERS = {
    "L0": "stdlib (core.trit_kinematic)",
    "L1": "numpy optional",
}
SEED = 696_120_266
SCANS = 256
SCAN_LEN = 128
VEL_LEN = 32


def probe(l1_available: bool | None = None) -> dict[str, bool]:
    """L0 is always present. L1 is present only if numpy imports."""
    present = {"L0": True, "L1": False}
    if l1_available is None:
        try:
            import numpy  # noqa: F401
            present["L1"] = True
        except Exception:
            present["L1"] = False
    else:
        present["L1"] = bool(l1_available)
    return present


def place(force_l0: bool = False, l1_available: bool | None = None) -> dict[str, Any]:
    """Place this land pin: L1 when numpy is present and not forced to L0, else L0."""
    have = probe(l1_available)
    chosen = DEFAULT_LAYER
    reason = None
    if force_l0:
        reason = "force_l0"
    elif have["L1"]:
        chosen = "L1"
    else:
        reason = "l1_numpy_absent"
    return {
        "repo": REPO,
        "domain": DOMAIN,
        "chosen": chosen,
        "default": DEFAULT_LAYER,
        "optional": list(OPTIONAL_LAYERS),
        "present": have,
        "c_kernel": False,
        "cpu_bound": True,
        "fallback_reason": reason,
    }


def make_workload(seed: int = SEED, scans: int = SCANS) -> list[tuple[list[float], list[float]]]:
    """Deterministic lidar-style scans and velocity windows."""
    rng = random.Random(seed)
    out = []
    for i in range(scans):
        scale = (0.2, 1.0, 5.0)[i % 3]
        scan = [rng.gauss(0.0, scale) for _ in range(SCAN_LEN - (i % 4))]
        if i % 37 == 0:
            scan = [0.0] * len(scan)  # gamma ~ 0 path
        vel = [rng.uniform(-4.0, 8.0) for _ in range(VEL_LEN)]
        out.append((scan, vel))
    return out


def pack_l0(scan: Sequence[float]) -> dict[str, Any]:
    return tk.winsor_p95_i2s(scan)


def pack_l1(scan: Sequence[float]) -> dict[str, Any]:
    """numpy Winsor-P95 / I2_S pack, same rules as core.trit_kinematic.winsor_p95_i2s."""
    import numpy as np

    vals = [float(v) for v in scan]
    pad = (4 - (len(vals) % 4)) % 4
    if pad:
        vals.extend([0.0] * pad)
    n = len(vals)
    if n == 0:
        return {"gamma": 0.0, "i2s_hex": "", "active": 0, "total": 0}
    a = np.asarray(vals, dtype=np.float64)
    ab = np.abs(a)
    cap = float(np.sort(ab)[int((n - 1) * 0.95)])
    gamma = float(np.minimum(ab, cap).sum()) / float(n)
    codes = np.zeros(n, dtype=np.uint8)
    active = 0
    if gamma >= 1e-9:
        thresh = 0.5 * gamma
        x = np.clip(a, -cap, cap)
        codes = np.where(x > thresh, 1, np.where(x < -thresh, 2, 0)).astype(np.uint8)
        active = int(np.count_nonzero(codes))
    c = codes.reshape(-1, 4)
    packed = (c[:, 0] | (c[:, 1] << 2) | (c[:, 2] << 4) | (c[:, 3] << 6)).astype(np.uint8)
    return {"gamma": round(gamma, 6), "i2s_hex": packed.tobytes().hex(), "active": active, "total": n}


def ingest_l0(scan: Sequence[float], velocity: Sequence[float]) -> dict[str, Any]:
    return tk.ingest_scan(scan, velocity)


def ingest_l1(scan: Sequence[float], velocity: Sequence[float]) -> dict[str, Any]:
    """L1 ingest: numpy pack, then the repo's own stdlib score/fold/horizon."""
    pack = pack_l1(scan)
    score = tk.structural_score(pack)
    fold = tk.kinematic_fold(velocity)
    mean_v = sum(velocity) / max(len(velocity), 1)
    var = sum((v - mean_v) ** 2 for v in velocity) / max(len(velocity), 1)
    std = math.sqrt(var) + 1e-9
    z = mean_v / std
    horizon = tk.collision_horizon(z, mean_v, 0.85)
    return {
        "i2s_hex": pack["i2s_hex"],
        "gamma": pack["gamma"],
        "structural_score": score,
        "mesh_fold": fold,
        "q_mark": horizon["q_mark"],
        "horizon_breach": horizon["horizon_breach"],
        "protocol": PROTOCOL,
        "backend": "juniorcloud_trit",
    }


def _run(fn: Callable, work) -> tuple[list[dict[str, Any]], float]:
    t0 = time.perf_counter()
    rows = [fn(s, v) for s, v in work]
    return rows, (time.perf_counter() - t0) * 1000.0


def _digest(rows: list[dict[str, Any]]) -> str:
    return hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()[:16]


def execute(force_l0: bool = False, l1_available: bool | None = None,
            l1_fn: Callable | None = None, work=None) -> dict[str, Any]:
    """Run the workload on L0 and, if placed on L1, on L1; keep L1 only on exact parity."""
    work = make_workload() if work is None else work
    placement = place(force_l0=force_l0, l1_available=l1_available)
    l0_rows, l0_ms = _run(ingest_l0, work)
    used = "L0"
    reason = placement["fallback_reason"]
    used_rows, used_ms = l0_rows, l0_ms
    l1_ms = None
    parity: dict[str, Any] = {"checked": False, "exact": None, "mismatches": None}
    if placement["chosen"] == "L1":
        fn = l1_fn or ingest_l1
        try:
            l1_rows, l1_ms = _run(fn, work)
            mism = sum(1 for a, b in zip(l0_rows, l1_rows) if a != b) + abs(len(l0_rows) - len(l1_rows))
            parity = {"checked": True, "exact": mism == 0, "mismatches": mism}
            if mism == 0:
                used, used_rows, used_ms, reason = "L1", l1_rows, l1_ms, None
            else:
                reason = "l1_parity_mismatch"
        except Exception as exc:  # numpy failure: fall back, never crash the pin
            parity = {"checked": True, "exact": False, "mismatches": None}
            reason = f"l1_error:{type(exc).__name__}"
    return {
        "placement": placement,
        "placed_layer": placement["chosen"],
        "layer_used": used,
        "fallback_reason": reason,
        "parity_vs_l0": parity,
        "scans": len(work),
        "l0_ms": round(l0_ms, 3),
        "l1_ms": None if l1_ms is None else round(l1_ms, 3),
        "used_ms": round(used_ms, 3),
        "speedup_vs_l0": round(l0_ms / used_ms, 2) if used_ms else None,
        "result_digest": _digest(used_rows),
        "l0_digest": _digest(l0_rows),
    }


def envelope_report(force_l0: bool = False, l1_available: bool | None = None,
                    l1_fn: Callable | None = None) -> dict[str, Any]:
    ex = execute(force_l0=force_l0, l1_available=l1_available, l1_fn=l1_fn)
    arch = platform.machine()
    note = f"{REPO} land pin envelope placed={ex['placed_layer']} used={ex['layer_used']} scans={ex['scans']}"
    close = hashlib.sha256(f"{PROTOCOL}|{RATE}|{note}|{ex['result_digest']}".encode()).hexdigest()[:16]
    return {
        "ok": True,
        "repo": REPO,
        "domain": DOMAIN,
        "registry_side": "land",
        "default_layer": DEFAULT_LAYER,
        "optional_layers": list(OPTIONAL_LAYERS),
        "layers": LAYERS,
        "c_kernel": False,
        "c_kernel_owner": "goldend",
        "cpu_bound": True,
        "protocol": PROTOCOL,
        "rate": RATE,
        "model_pull": False,
        "bind": BIND,
        "hid_on_equity": False,
        "home_is_linux_kernel_tree": False,
        "host_arch": arch,
        "watts_measured": False,
        "m4_claim_used": False,
        "boundary": "user-space",
        **ex,
        "note": note,
        "close": close,
    }


INVARIANTS = {
    "repo": REPO,
    "domain": "land",
    "default_layer": "L0",
    "optional_layers": ["L1"],
    "c_kernel": False,
    "cpu_bound": True,
    "protocol": PROTOCOL,
    "rate": 0.05,
    "model_pull": False,
    "bind": "127.0.0.1",
    "hid_on_equity": False,
    "home_is_linux_kernel_tree": False,
    "watts_measured": False,
}


def selftest() -> dict[str, Any]:
    rep = envelope_report()
    for k, v in INVARIANTS.items():
        assert rep[k] == v, (k, rep[k], v)
    assert rep["layer_used"] in ("L0", "L1")
    assert rep["result_digest"] == rep["l0_digest"]
    forced = envelope_report(force_l0=True)
    assert forced["layer_used"] == "L0" and forced["fallback_reason"] == "force_l0"
    missing = envelope_report(l1_available=False)
    assert missing["layer_used"] == "L0" and missing["fallback_reason"] == "l1_numpy_absent"
    if rep["placement"]["present"]["L1"]:
        assert rep["layer_used"] == "L1" and rep["parity_vs_l0"]["exact"] is True
    return {
        "ok": True,
        "selftest": "PASS",
        "repo": REPO,
        "placed_layer": rep["placed_layer"],
        "layer_used": rep["layer_used"],
        "parity_vs_l0": rep["parity_vs_l0"],
        "forced_l0": forced["layer_used"],
        "missing_l1": missing["layer_used"],
        "close": rep["close"],
        "watts_measured": False,
    }


def main(argv: list[str] | None = None) -> int:
    import argparse

    ap = argparse.ArgumentParser(description="JuniorDrive land-pin compute envelope (user-space)")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--force-l0", action="store_true")
    args = ap.parse_args(argv)
    if args.selftest and not args.force_l0:
        out = selftest()
    else:
        out = envelope_report(force_l0=args.force_l0)
        if args.selftest:
            out["selftest"] = "PASS" if out["layer_used"] == "L0" and out["result_digest"] == out["l0_digest"] else "FAIL"
    if args.json or args.selftest:
        print(json.dumps(out, indent=2))
    else:
        print(f"{REPO} domain={DOMAIN} default={DEFAULT_LAYER} optional={list(OPTIONAL_LAYERS)} "
              f"placed={out['placed_layer']} used={out['layer_used']} c_kernel={out['c_kernel']} "
              f"parity={out['parity_vs_l0']} l0_ms={out['l0_ms']} used_ms={out['used_ms']} "
              f"protocol={PROTOCOL} rate={RATE} bind={BIND} watts_measured=False")
    return 0 if out.get("selftest", "PASS") == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
