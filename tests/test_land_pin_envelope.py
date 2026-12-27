"""Tests for core.land_pin_envelope (JuniorDrive land-pin compute envelope).

Protocol goldend-osai-omega/1. Run from the repo root:
    python3 -m unittest tests.test_land_pin_envelope -v
"""
from __future__ import annotations

import unittest

from core import land_pin_envelope as env
from core import trit_kinematic as tk


def _numpy_present() -> bool:
    try:
        import numpy  # noqa: F401
        return True
    except Exception:
        return False


class LandPinEnvelopeTest(unittest.TestCase):
    def test_invariants(self):
        rep = env.envelope_report()
        for k, v in env.INVARIANTS.items():
            self.assertEqual(rep[k], v, k)
        self.assertEqual(rep["registry_side"], "land")
        self.assertEqual(rep["c_kernel_owner"], "goldend")
        self.assertIs(rep["m4_claim_used"], False)
        self.assertEqual(rep["boundary"], "user-space")
        self.assertTrue(rep["host_arch"])

    def test_default_placement_uses_l1_when_numpy_present(self):
        rep = env.envelope_report()
        if _numpy_present():
            self.assertEqual(rep["placed_layer"], "L1")
            self.assertEqual(rep["layer_used"], "L1")
            self.assertIsNone(rep["fallback_reason"])
            self.assertTrue(rep["parity_vs_l0"]["checked"])
        else:
            self.assertEqual(rep["layer_used"], "L0")
            self.assertEqual(rep["fallback_reason"], "l1_numpy_absent")

    def test_exact_parity_with_repo_core(self):
        if not _numpy_present():
            self.skipTest("numpy absent")
        work = env.make_workload()
        for scan, vel in work:
            self.assertEqual(env.ingest_l1(scan, vel), tk.ingest_scan(scan, vel))
        for scan in ([], [0.0], [1.0, -2.0, 3.0], [0.0] * 7, [1e-12] * 8):
            self.assertEqual(env.pack_l1(scan), tk.winsor_p95_i2s(scan))
        rep = env.envelope_report()
        self.assertEqual(rep["parity_vs_l0"], {"checked": True, "exact": True, "mismatches": 0})
        self.assertEqual(rep["result_digest"], rep["l0_digest"])

    def test_force_l0(self):
        rep = env.envelope_report(force_l0=True)
        self.assertEqual(rep["placed_layer"], "L0")
        self.assertEqual(rep["layer_used"], "L0")
        self.assertEqual(rep["fallback_reason"], "force_l0")
        self.assertEqual(rep["result_digest"], rep["l0_digest"])
        self.assertEqual(env.place(force_l0=True)["chosen"], "L0")

    def test_missing_l1_falls_back(self):
        rep = env.envelope_report(l1_available=False)
        self.assertEqual(rep["placed_layer"], "L0")
        self.assertEqual(rep["layer_used"], "L0")
        self.assertEqual(rep["fallback_reason"], "l1_numpy_absent")
        self.assertFalse(rep["placement"]["present"]["L1"])

    def test_parity_mismatch_falls_back(self):
        def bad(scan, vel):
            row = dict(tk.ingest_scan(scan, vel))
            row["gamma"] = row["gamma"] + 1.0
            return row
        rep = env.envelope_report(l1_available=True, l1_fn=bad)
        self.assertEqual(rep["placed_layer"], "L1")
        self.assertEqual(rep["layer_used"], "L0")
        self.assertEqual(rep["fallback_reason"], "l1_parity_mismatch")
        self.assertFalse(rep["parity_vs_l0"]["exact"])
        self.assertEqual(rep["result_digest"], rep["l0_digest"])

    def test_l1_error_falls_back(self):
        def boom(scan, vel):
            raise RuntimeError("simulated L1 failure")
        rep = env.envelope_report(l1_available=True, l1_fn=boom)
        self.assertEqual(rep["layer_used"], "L0")
        self.assertEqual(rep["fallback_reason"], "l1_error:RuntimeError")
        self.assertEqual(rep["result_digest"], rep["l0_digest"])

    def test_place_never_reports_c_kernel(self):
        for kw in ({}, {"force_l0": True}, {"l1_available": False}, {"l1_available": True}):
            p = env.place(**kw)
            self.assertIs(p["c_kernel"], False)
            self.assertEqual(p["default"], "L0")
            self.assertEqual(p["optional"], ["L1"])
            self.assertIn(p["chosen"], ("L0", "L1"))

    def test_deterministic_close(self):
        a = env.envelope_report()
        b = env.envelope_report()
        self.assertEqual(a["close"], b["close"])
        self.assertEqual(len(a["close"]), 16)

    def test_selftest(self):
        out = env.selftest()
        self.assertEqual(out["selftest"], "PASS")


if __name__ == "__main__":
    unittest.main()
