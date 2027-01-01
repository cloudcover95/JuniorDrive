# SPDX-License-Identifier: MIT
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "core"))
import fuel  # noqa: E402

S = [(6000, 250000, 900, 300, 1000)]


class T(unittest.TestCase):
    def test_power_parity_dyno173(self):
        # dyno173 formula: tq*rpm*10472//100000000
        self.assertEqual(fuel.power_milli_kw(6000, 250000),
                         250000 * 6000 * 10472 // 100000000)

    def test_fuel_flow_known(self):
        cfg = fuel.prepare()
        r = fuel.step(cfg, 6000, 250000, 900, 300, 1000)
        p = fuel.power_milli_kw(6000, 250000)
        self.assertEqual(r[1], p * 1000000 // (300 * 44000))
        self.assertGreater(r[4], 200000)  # bsfc milli g/kWh
        self.assertLess(r[4], 350000)

    def test_air_estimator(self):
        cfg = fuel.prepare()
        # air 147 g/s at lambda 1 gasoline -> 10 g/s fuel
        self.assertEqual(fuel.air_fuel_mg_s(cfg, 147000, 1000),
                         10000)

    def test_lambda_trit_deadband(self):
        self.assertEqual(fuel.lambda_trit(1100), 1)
        self.assertEqual(fuel.lambda_trit(900), -1)
        self.assertEqual(fuel.lambda_trit(1000), 0)
        self.assertEqual(fuel.lambda_trit(1020), 0)

    def test_duty_held_not_trimmed(self):
        cfg = fuel.prepare(injectors=1,
                           flow_milli_cc_min=100000)
        r = fuel.step(cfg, 6000, 250000, 900, 300, 1000)
        self.assertGreater(r[3], 1000)
        self.assertEqual(fuel.DECISIONS[r[6]], "held")
        rec = fuel.record(cfg, S)
        self.assertFalse(rec["allow"])
        self.assertFalse(rec["votes"]["duty_bounded"])

    def test_zero_power_passed(self):
        cfg = fuel.prepare()
        r = fuel.step(cfg, 0, 0, 1000, 300, 1000)
        self.assertEqual(fuel.DECISIONS[r[6]], "passed")
        self.assertEqual(r[1], 0)

    def test_float_bool_refused(self):
        cfg = fuel.prepare()
        with self.assertRaises(fuel.FuelViolation):
            fuel.step(cfg, 6000.0, 250000, 900, 300, 1000)
        with self.assertRaises(fuel.FuelViolation):
            fuel.step(cfg, True, 250000, 900, 300, 1000)
        with self.assertRaises(fuel.FuelViolation):
            fuel.prepare(fuel="rocket")

    def test_custom_override_labelled(self):
        cfg = fuel.prepare(lhv_milli_mj_kg=43000)
        self.assertEqual(cfg[7], 4)
        self.assertEqual(fuel.record(cfg, S)["custom_mask"], 4)

    def test_summary_no_seal_denominator(self):
        cfg = fuel.prepare()
        s = fuel.summary(cfg, S * 10)
        self.assertIsNone(s["close"])
        self.assertFalse(s["record"])
        self.assertEqual(s["passed"] + s["photon"]
                         + s["etched"] + s["held"],
                         s["denominator"])

    def test_record_seal_verify_tamper(self):
        cfg = fuel.prepare()
        rec = fuel.record(cfg, S)
        self.assertTrue(fuel.verify(rec))
        rec["used_milli_l"] += 1
        self.assertFalse(fuel.verify(rec))

    def test_compare_deadband(self):
        long_s = [(6000, 250000, 900, 300, 120000)]
        a = fuel.record(fuel.prepare(), long_s)
        b = fuel.record(fuel.prepare(fuel="e85"), long_s)
        c = fuel.compare(a, b)
        self.assertEqual(c["trit"], 1)  # e85 uses more volume
        self.assertEqual(fuel.compare(a, a)["trit"], 0)

    def test_flags_bench_deterministic(self):
        self.assertEqual(fuel.FLAG_MASK, 0)
        self.assertEqual(fuel.JUNIOR_SVD, 0)
        b1, b2 = fuel.bench(), fuel.bench()
        self.assertEqual(b1, b2)
        self.assertEqual(b1["n"], 400)
        self.assertTrue(b1["chain_ok"])


if __name__ == "__main__":
    unittest.main()
