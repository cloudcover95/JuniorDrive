# SPDX-License-Identifier: MIT
import os, sys, unittest
sys.path.insert(0, os.path.join(
    os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
try:
    import ion
except ImportError:
    sys.path.insert(0, os.path.join(
        os.path.dirname(__file__), "..", "core"))
    import ion

SAMPLES = [(4000 + (i % 40) * 400,
            50 + (i % 25) * 20,
            20000 + (i % 16) * 5000,
            90000 + (i % 7) * 3000, 100)
           for i in range(400)]


class IonTest(unittest.TestCase):
    def test_below_onset_passed(self):
        cfg = ion.prepare(gap_milli_mm=10000)
        r = ion.step(cfg, 4000, 100, 50000, 101325,
                     100)
        self.assertEqual(r[7], 0)
        self.assertEqual(r[6], 0)

    def test_above_onset_dose(self):
        cfg = ion.prepare(gap_milli_mm=5000)
        r = ion.step(cfg, 16000, 200, 50000, 101325,
                     100)
        self.assertGreater(r[7], 0)
        self.assertGreater(r[2], 0)
        self.assertEqual(r[1], 3200)

    def test_sense_only_generates_nothing(self):
        cfg = ion.prepare("ion_sense",
                          gap_milli_mm=1000)
        r = ion.step(cfg, 20000, 500, 50000, 101325,
                     100)
        self.assertEqual(r[7], 0)
        self.assertEqual(r[2], 0)

    def test_ozone_bound_held_never_trimmed(self):
        cfg = ion.prepare(gap_milli_mm=5000)
        r = ion.step(cfg, 19600, 530, 20000, 101325,
                     100)
        self.assertGreater(r[3], 100)
        self.assertEqual(r[6], 3)

    def test_breakdown_held(self):
        cfg = ion.prepare("bipolar",
                          gap_milli_mm=1000)
        r = ion.step(cfg, 20000, 10, 95000, 101325,
                     100)
        self.assertEqual(r[6], 3)

    def test_benefit_sealed_zero(self):
        self.assertEqual(
            ion.SEALED["benefit_claim_milli"], 0)
        with self.assertRaises(ion.IonViolation):
            ion.resolve_vars(
                {"benefit_claim_milli": 500})
        with self.assertRaises(ion.IonViolation):
            ion.resolve_vars({"hv_enable": 1})

    def test_float_bool_refused(self):
        cfg = ion.prepare()
        with self.assertRaises(ion.IonViolation):
            ion.step(cfg, 12.0, 100, 50000, 101325,
                     100)
        with self.assertRaises(ion.IonViolation):
            ion.step(cfg, True, 100, 50000, 101325,
                     100)

    def test_pack_gaia_ms(self):
        pos, neg = ion.masks([0, 1, -1, 0] + [0] * 60)
        self.assertEqual(ion.pack_masks(pos, neg)[0],
                         0x24)
        self.assertEqual(
            ion.pack_masks(pos, neg, "ms")[0], 0x49)
        self.assertEqual(
            ion.unpack_masks(ion.pack_masks(pos, neg)),
            (pos, neg))

    def test_gate_tie_photon(self):
        self.assertEqual(ion.classify(-320), 1)
        self.assertEqual(ion.classify(-319), 2)
        self.assertEqual(ion.classify(-321), 0)

    def test_desk_abstain_denominator(self):
        d = ion.desk(SAMPLES, gap_milli_mm=5000)
        self.assertEqual(d["denominator"], 5)
        self.assertTrue(d["paper_only"])
        self.assertFalse(d["advice"])
        for row in d["rows"]:
            self.assertEqual(
                row["benefit_claim_milli"], 0)

    def test_ledger_and_record_verify(self):
        cfg = ion.prepare(gap_milli_mm=5000)
        led = ion.quant_ledger(cfg, SAMPLES, "t238")
        self.assertTrue(ion.verify_ledger(led))
        self.assertEqual(len(led), 6)
        prepared = ion.plane_rows(cfg, SAMPLES, "t238")
        fp, fn = ion.fold_masks(prepared)
        rec = ion.infer(cfg, SAMPLES,
                        ion.vec_of(fp, fn), "t238")
        self.assertTrue(ion.verify(rec))
        self.assertEqual(rec["flag_mask"], 0)
        self.assertFalse(rec["flags"]["hv_enable"])

    def test_bench_deterministic(self):
        a, b = ion.bench(), ion.bench()
        self.assertEqual(a, b)
        self.assertEqual(a["n"], 400)
        self.assertEqual(
            a["passed"] + a["photon"] + a["etched"]
            + a["held"], 400)
        self.assertTrue(a["ledger_ok"])
        self.assertTrue(a["chain_ok"])


if __name__ == "__main__":
    unittest.main()
