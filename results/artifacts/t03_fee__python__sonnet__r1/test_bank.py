import unittest
from bank import processing_fee as f


class T(unittest.TestCase):
    def test_basic_round_up(self):
        self.assertEqual(f(10000, 0), 320)
        self.assertEqual(f(1999, 0), 88)  # 57.971 -> 58 + 30

    def test_discount_ignored(self):
        self.assertEqual(f(10000, 5000), f(10000, 0))
        self.assertEqual(f(10000, 10000), 320)

    def test_minimum(self):
        self.assertEqual(f(100, 0), 50)   # 3+30=33 -> 50
        self.assertEqual(f(50, 0), 50)

    def test_cap_at_gross(self):
        self.assertEqual(f(49, 0), 49)
        self.assertEqual(f(10, 5), 10)
        self.assertEqual(f(0, 0), 0)

    def test_exact_no_extra_round(self):
        self.assertEqual(f(1000, 0), 59)  # 29 exactly + 30

    def test_large_exact(self):
        g = 10**12
        self.assertEqual(f(g, 0), 29 * 10**9 + 30)
        self.assertEqual(f(g - 1, 0), 29 * 10**9 + 30 - 0)  # ceil(28999999999.971)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            f(100, 101)


if __name__ == "__main__":
    unittest.main()
