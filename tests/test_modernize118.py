# SPDX-License-Identifier: MIT
import math, unittest
from core.modernize118 import drive_inference, receipt, REGISTRY

class TestModernize118(unittest.TestCase):
    def test_conservation(self):
        scan = [10 + 5 * math.sin(i / 3) for i in range(64)]
        out = drive_inference(scan, 5.0)
        self.assertEqual(sum(out["classes"].values()), 64)
        self.assertFalse(out["flags"]["ue5_launch"])
        self.assertFalse(REGISTRY["frameforge_arena_touched"])
    def test_axis_reject(self):
        with self.assertRaises(ValueError):
            drive_inference([-1, 2], 5.0)
    def test_receipt_chain(self):
        out = receipt([8, 9, 10, 11], [5, 5.2, 4.8])
        self.assertEqual(out["prev_close"], "ea9f9de22b70a1f6")
        self.assertEqual(len(out["close_256"]), 64)

if __name__ == "__main__":
    unittest.main()
