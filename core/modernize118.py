# SPDX-License-Identifier: MIT
"""Modernize118: Goldend x SceneForge x JuniorDrive inference.

Standalone stdlib slice committed to JuniorDrive (slot17 cad) by
Cloud direction 2026-12-29. Drive scan ingest + robust-z +
collision horizon + black-hole horizon classes, conservation
exact, sign/magnitude separate, axis contracts. SceneForge is
generative (FrameForge arena untouched), goldend slot28,
web3node slot13, registry28/22. Paper-only, loopback, flags
mint/socket/fetch/model_pull/ue5_launch/ml_kem=false,
watts_measured=false, no SVD.
"""
from __future__ import annotations
import hashlib, math, statistics

PROTOCOL = "goldend-osai-omega/1"
RATE = 0.05
BIND = "127.0.0.1"
FLAGS = {"mint": False, "socket": False, "fetch": False,
         "model_pull": False, "ue5_launch": False, "ml_kem": False}
REGISTRY = {"sceneforge": "generative_no_slot", "juniordrive_slot": 17,
            "goldend_slot": 28, "web3node_slot": 13,
            "frameforge_arena_touched": False}

def robust_z(values):
    v = [float(x) for x in values]
    if len(v) < 3:
        return 0.0
    med = statistics.median(v)
    mad = statistics.median([abs(x - med) for x in v])
    if mad == 0:
        return 0.0
    return round(0.6745 * (v[-1] - med) / mad, 6)

def shannon_entropy(values, bins=10):
    v = [float(x) for x in values]
    if len(v) < 2 or max(v) == min(v):
        return 0.0
    lo, hi = min(v), max(v)
    counts = [0] * bins
    for x in v:
        counts[min(bins - 1, int((x - lo) / (hi - lo) * bins))] += 1
    return round(-sum((c / len(v)) * math.log2(c / len(v))
                      for c in counts if c), 6)

def collision_horizon(z_score, current_speed, q_threshold=0.85,
                      target_speed=5.0):
    delta = max(current_speed - target_speed, 0.0)
    a_hat = (delta / max(target_speed, 1e-9)) + 0.1
    q_mark = 1.0 - math.exp(-(abs(z_score) * a_hat))
    return {"q_mark": round(q_mark, 4),
            "horizon_breach": q_mark >= q_threshold}

def drive_inference(scan, velocity):
    beams = [float(x) for x in scan]
    if not beams or any(not math.isfinite(x) or x < 0 for x in beams):
        raise ValueError("finite non-negative scan required")
    vel = (list(velocity) if isinstance(velocity, (list, tuple))
           else [float(velocity)] * 6)
    z = robust_z(beams)
    horizon = collision_horizon(z, statistics.fmean(vel))
    classes = {"inside_horizon": 0, "photon_sphere": 0,
               "accretion": 0, "escaped": 0}
    med = statistics.median(beams) or 1.0
    for b in beams:
        r = b / med
        if r < 0.5:
            classes["inside_horizon"] += 1
        elif r < 0.75:
            classes["photon_sphere"] += 1
        elif r < 1.5:
            classes["accretion"] += 1
        else:
            classes["escaped"] += 1
    assert sum(classes.values()) == len(beams)
    return {"z": z, "collision_horizon": horizon, "classes": classes,
            "conservation": len(beams),
            "scan_entropy": shannon_entropy(beams),
            "sign_channel": (z > 0) - (z < 0),
            "magnitude_channel": round(min(1.0, abs(z) / 4.0), 6),
            "protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "registry": REGISTRY,
            "paper": True, "watts_measured": False}

def receipt(scan, velocity, prev="ea9f9de22b70a1f6"):
    out = drive_inference(scan, velocity)
    note = f"modernize118 drive{out['conservation']} z{out['z']}"
    close = hashlib.sha256(f"{prev}:{note}".encode()).hexdigest()
    return {**out, "prev_close": prev, "close": close[:16],
            "close_256": close}
