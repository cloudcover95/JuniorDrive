import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__),
                                "..", "core"))
import dev  # noqa: E402


class T(unittest.TestCase):
    def test_validate(self):
        self.assertTrue(dev.validate())

    def test_done0(self):
        self.assertEqual(dev.bench()["done"], 0)

    def test_flags_false(self):
        self.assertFalse(any(dev.FLAGS.values()))

    def test_no_svd(self):
        self.assertEqual(dev.JUNIOR_SVD, 0)

    def test_apache_gpl_not_vendorable(self):
        for i in dev.ITEMS:
            if i[0] in ("ros2-bridge", "ethercat-adapter",
                        "drive-loop", "scene-phase0"):
                self.assertFalse(dev.vendorable(i), i[0])

    def test_deps_ordered(self):
        seen = set()
        for i in dev.ITEMS:
            self.assertTrue(set(i[5]) <= seen, i[0])
            seen.add(i[0])

    def test_deterministic(self):
        self.assertEqual(dev.bench(), dev.bench())


if __name__ == "__main__":
    unittest.main()
