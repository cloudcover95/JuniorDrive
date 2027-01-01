# SPDX-License-Identifier: MIT
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve()
                       .parents[1] / "core"))
import dyno


class DynoTest(unittest.TestCase):
    def test_obd_rpm(self):
        # ((0x1A*256)+0xF8)/4 = 1726 rpm
        self.assertEqual(dyno.obd(0x0C, [0x1A, 0xF8]),
                         {"pid": 0x0C, "rpm_milli": 1726000})

    def test_obd_scalars(self):
        self.assertEqual(dyno.obd(0x0D, [88])
                         ["speed_milli_kmh"], 88000)
        self.assertEqual(dyno.obd(0x05, [130])
                         ["coolant_milli_c"], 90000)
        self.assertEqual(dyno.obd(0x11, [255])
                         ["throttle_milli_pct"], 100000)
        self.assertEqual(dyno.obd(0x0B, [101])
                         ["map_milli_kpa"], 101000)

    def test_obd_refused(self):
        with self.assertRaises(ValueError):
            dyno.obd(0x99, [1])
        with self.assertRaises(ValueError):
            dyno.obd(0x0C, [1])
        with self.assertRaises(ValueError):
            dyno.obd(0x0D, [256])

    def test_power_and_run(self):
        # 200 Nm at 6000 rpm = 125.66 kW
        self.assertEqual(dyno.power_milli_kw(6000, 200000),
                         125664)
        rec = dyno.run([(2000, 180000), (6000, 200000)])
        self.assertEqual(rec["peak_milli_kw"], 125664)
        self.assertEqual(rec["peak_kw_rpm"], 6000)
        self.assertEqual(rec["peak_torque_milli_nm"], 200000)

    def test_delta_deadband(self):
        self.assertEqual(dyno.delta_trit(100000, 101000), 1)
        self.assertEqual(dyno.delta_trit(100000, 99000), -1)
        self.assertEqual(dyno.delta_trit(100000, 100400), 0)

    def test_write_refused_flags(self):
        with self.assertRaises(ValueError):
            dyno.profile("x", [(2000, 180000)], write=True)
        self.assertFalse(dyno.FLAGS["ecu_write"])
        self.assertFalse(dyno.FLAGS["flash"])
        self.assertFalse(dyno.FLAGS["actuate"])
        self.assertFalse(dyno.FLAGS["hardware_present"])
        self.assertEqual(dyno.JUNIOR_SVD, 0)

    def test_pore_ledger_bench(self):
        self.assertTrue(dyno.pore()["allow"])
        self.assertFalse(dyno.pore(no_flash=False)["allow"])
        b1, b2 = dyno.bench(), dyno.bench()
        self.assertEqual(b1, b2)
        self.assertTrue(b1["chain_ok"])
        self.assertEqual(b1["trit"], 1)
        chain = dyno.ledger([{"a": 1}])
        chain[0]["rec"]["a"] = 2
        self.assertFalse(dyno.verify(chain))


if __name__ == "__main__":
    unittest.main()
