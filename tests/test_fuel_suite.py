# SPDX-License-Identifier: MIT
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__),
                                "..", "core"))
sys.path.insert(0, os.path.dirname(__file__))
try:
    import suite as m
except ImportError:
    import fuel_suite as m

S = [(6000, 250000, 900, 300, 1000)] * 64
BENCH_S = [(2000 + (i % 40) * 125,
            180000 + (i % 25) * 4000,
            900 + (i % 16) * 10,
            280 + (i % 7) * 10, 100)
           for i in range(400)]


class T(unittest.TestCase):
    def test_fuel236_parity(self):
        cfg = m.prepare()
        r = m.step(cfg, 6000, 250000, 900, 300, 1000)
        p = 250000 * 6000 * 10472 // 100000000
        self.assertEqual(r[0], p)
        self.assertEqual(r[1], p * 1000000 // (300 * 44000))
        s = m.summary(cfg, BENCH_S)
        self.assertEqual(s["used_milli_l"], 423)
        self.assertEqual(s["peak_milli_kw"], 198706)
        self.assertEqual(s["peak_duty_milli"], 596)
        self.assertEqual(s["etched"], 400)

    def test_pack_gaia_ms(self):
        pos, neg = m.masks([0, 1, -1, 0] + [0] * 60)
        self.assertEqual(m.pack_masks(pos, neg)[0], 0x24)
        self.assertEqual(m.pack_masks(pos, neg, "ms")[0],
                         0x49)
        self.assertEqual(m.unpack_masks(
            m.pack_masks(pos, neg)), (pos, neg))
        self.assertEqual(m.unpack_masks(
            m.pack_masks(pos, neg, "ms"), "ms"),
            (pos, neg))
        with self.assertRaises(m.SuiteViolation):
            m.unpack_masks(bytes([0xFF] * 16))

    def test_quantize_deadband(self):
        pos, neg, gamma, zero = m.quantize64(
            [1000] * 32 + [-1000] * 32)
        self.assertEqual(pos.bit_count(), 32)
        self.assertEqual(neg.bit_count(), 32)
        self.assertEqual(zero, 0)
        pos, neg, gamma, zero = m.quantize64([0] * 64)
        self.assertEqual((pos, neg, gamma), (0, 0, 0))
        self.assertEqual(zero, 1000)

    def test_plane_rows_present_absent(self):
        cfg = m.prepare()
        prepared = m.plane_rows(cfg, BENCH_S, "s1")
        self.assertEqual(len(prepared[2]), 6)
        self.assertGreater(prepared[1].bit_count(), 0)
        zero = m.plane_rows(cfg, [(0, 0, 1000, 300, 100)] * 64,
                            "s1")
        self.assertEqual(zero[1], 0)
        for e in zero[2]:
            self.assertEqual(e[5], 0)
            self.assertEqual((e[2], e[3]), (0, 0))
        with self.assertRaises(m.SuiteViolation):
            m.plane_rows(cfg, BENCH_S, "")

    def test_score_gate_tie_photon(self):
        self.assertEqual(m.classify(-320), 1)
        self.assertEqual(m.classify(-319), 2)
        self.assertEqual(m.classify(-321), 0)
        pos, neg = m.masks([1] * 64)
        self.assertEqual(m.score_masks(pos, neg, pos, neg),
                         704)

    def test_fold_reflect(self):
        cfg = m.prepare()
        prepared = m.plane_rows(cfg, BENCH_S, "s1")
        fp, fn = m.fold_masks(prepared)
        self.assertEqual(fp & fn, 0)
        mask = 1
        self.assertEqual(m.reflect(m.reflect(mask, "x"), "x"),
                         mask)
        folds = m.glass_folds(prepared)
        self.assertEqual(
            folds["denominator"],
            prepared[1].bit_count() * 4)
        self.assertEqual(
            folds["etched"] + folds["photon"]
            + folds["passed"], folds["denominator"])

    def test_desk_paper_abstain_denominator(self):
        d = m.desk(BENCH_S)
        self.assertEqual(d["denominator"], 4)
        self.assertTrue(d["paper_only"])
        self.assertFalse(d["advice"])
        self.assertFalse(d["executed"])
        self.assertEqual(d["rows"][0]["trit"], 0)
        out = m.score_outcomes([(1, 1), (-1, 1), (0, 1)])
        self.assertEqual(out, {"hit": 1, "miss": 1,
                               "abstain": 1,
                               "denominator": 3})

    def test_ledger_chain_tamper(self):
        cfg = m.prepare()
        ledger = m.quant_ledger(cfg, BENCH_S, "s1")
        self.assertEqual(len(ledger), 6)
        self.assertTrue(m.verify_ledger(ledger))
        for rec in ledger:
            self.assertEqual(rec["float_bytes"], 0)
            self.assertEqual(rec["embed_mode"], "tied")
        ledger[2]["gamma_milli"] += 1
        self.assertFalse(m.verify_ledger(ledger))

    def test_infer_record_verify_flags(self):
        cfg = m.prepare()
        prepared = m.plane_rows(cfg, BENCH_S, "s1")
        fp, fn = m.fold_masks(prepared)
        rec = m.infer(cfg, BENCH_S, m.vec_of(fp, fn), "s1")
        self.assertEqual(rec["schema"],
                         "juniorllm-inference-run/1")
        self.assertTrue(m.verify(rec))
        self.assertEqual(rec["flag_mask"], 0)
        self.assertFalse(rec["flags"]["ecu_write"])
        self.assertFalse(rec["flags"]["train"])
        self.assertTrue(rec["weights_absent"])
        self.assertEqual(rec["telemetry"]["float_bytes"], 0)
        self.assertEqual(len(rec["pipes"]), 6)
        rec["score"] += 1
        self.assertFalse(m.verify(rec))

    def test_vars_sealed_candidate(self):
        self.assertEqual(m.resolve_vars()["margin_thr"], 40)
        self.assertEqual(
            m.resolve_vars({"margin_thr": 10})["margin_thr"],
            10)
        with self.assertRaises(m.SuiteViolation):
            m.resolve_vars({"gate": 0})
        with self.assertRaises(m.SuiteViolation):
            m.resolve_vars({"nope": 1})
        with self.assertRaises(m.SuiteViolation):
            m.resolve_vars({"margin_thr": 1.5})

    def test_rails_probe_float_refused(self):
        self.assertEqual(m.rail("mce:temporals")["rail"],
                         "mce:temporals")
        with self.assertRaises(m.SuiteViolation):
            m.rail("mce")
        self.assertEqual(m.probe("metal")["state"],
                         "skip_absent")
        cfg = m.prepare()
        with self.assertRaises(m.SuiteViolation):
            m.step(cfg, 6000.0, 250000, 900, 300, 1000)
        with self.assertRaises(m.SuiteViolation):
            m.step(cfg, True, 250000, 900, 300, 1000)

    def test_bench_deterministic(self):
        a = m.bench()
        b = m.bench()
        self.assertEqual(a, b)
        self.assertTrue(a["chain_ok"])
        self.assertTrue(a["ledger_ok"])
        self.assertEqual(a["used_milli_l"], 423)
        self.assertEqual(a["ledger_records"], 6)
        self.assertEqual(m.status()["roadmap_done"], 0)
        self.assertGreater(len(m.audit()), 8)


if __name__ == "__main__":
    unittest.main()
