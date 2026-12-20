#!/usr/bin/env python3
"""JuniorCloud trit/I2_S kinematic core for JuniorDrive.
Protocol: goldend-osai-omega/1

Replaces the SVD mesh path with Winsor-P95 → trit → I2_S packing
and a simple active-trit structural score. No scipy. No external SVD.
"""
from __future__ import annotations

import math
from typing import List, Sequence

def winsor_p95_i2s(values: Sequence[float]) -> dict:
    vals = [float(v) for v in values]
    pad = (4 - (len(vals) % 4)) % 4
    if pad:
        vals.extend([0.0] * pad)
    n = len(vals)
    if n == 0:
        return {"gamma": 0.0, "i2s_hex": "", "active": 0, "total": 0}
    abs_sorted = sorted(abs(v) for v in vals)
    cap = abs_sorted[int((n - 1) * 0.95)]
    gamma = sum(min(abs(v), cap) for v in vals) / float(n)
    packed = bytearray(n // 4)
    active = 0
    if gamma >= 1e-9:
        thresh = 0.5 * gamma
        for b in range(n // 4):
            acc = 0
            for k in range(4):
                x = max(-cap, min(cap, vals[(b << 2) + k]))
                code = 1 if x > thresh else (2 if x < -thresh else 0)
                if code:
                    active += 1
                acc |= code << (k << 1)
            packed[b] = acc
    return {
        "gamma": round(gamma, 6),
        "i2s_hex": bytes(packed).hex(),
        "active": active,
        "total": n,
    }

def structural_score(pack: dict) -> float:
    """Active-trit ratio as a stand-in for structural deviation.
    Higher active ratio = more structure present.
    """
    if pack["total"] == 0:
        return 0.0
    return round(pack["active"] / pack["total"], 4)

def kinematic_fold(velocity: Sequence[float]) -> float:
    if len(velocity) < 5:
        return 0.0
    mean = sum(velocity) / len(velocity)
    var = sum((v - mean) ** 2 for v in velocity) / len(velocity)
    return round(math.sqrt(var) / (abs(mean) + 1e-9), 4)

def collision_horizon(z_score: float, current_speed: float, q_threshold: float = 0.85, target_speed: float = 5.0) -> dict:
    delta = max(current_speed - target_speed, 0.0)
    a_hat = (delta / max(target_speed, 1e-9)) + 0.1
    q_mark = 1.0 - math.exp(-(abs(z_score) * a_hat))
    return {
        "q_mark": round(q_mark, 4),
        "horizon_breach": q_mark >= q_threshold,
    }

def ingest_scan(scan: Sequence[float], velocity: Sequence[float], q_threshold: float = 0.85) -> dict:
    """Trit-pack a lidar/camera/radar scan and return a JuniorCloud-style state."""
    pack = winsor_p95_i2s(scan)
    score = structural_score(pack)
    fold = kinematic_fold(velocity)
    mean_v = sum(velocity) / max(len(velocity), 1)
    # crude z
    var = sum((v - mean_v) ** 2 for v in velocity) / max(len(velocity), 1)
    std = math.sqrt(var) + 1e-9
    z = mean_v / std
    horizon = collision_horizon(z, mean_v, q_threshold)
    return {
        "i2s_hex": pack["i2s_hex"],
        "gamma": pack["gamma"],
        "structural_score": score,
        "mesh_fold": fold,
        "q_mark": horizon["q_mark"],
        "horizon_breach": horizon["horizon_breach"],
        "protocol": "goldend-osai-omega/1",
        "backend": "juniorcloud_trit",
    }
