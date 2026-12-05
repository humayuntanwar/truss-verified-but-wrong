import unittest
from bank import processing_fee as f


class T(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(f(10000, 0), 320)

    def test_discount_ignored(self):
        self.assertEqual(f(10000, 5000), 320)
        self.assertEqual(f(10000, 10000), 320)

    def test_round_up(self):
        self.assertEqual(f(1001, 0), 60)   # 29.029 -> 30
        self.assertEqual(f(1000, 0), 59)   # exactly 29

    def test_minimum(self):
        self.assertEqual(f(100, 0), 50)    # 3+30=33 -> 50
        self.assertEqual(f(600, 0), 50)    # 18+30=48 -> 50
        self.assertEqual(f(690, 0), 51)    # 20.01->21+30=51

    def test_cap(self):
        self.assertEqual(f(49, 0), 49)
        self.assertEqual(f(10, 5), 10)
        self.assertEqual(f(50, 0), 50)
        self.assertEqual(f(0, 0), 0)

    def test_large_exact(self):
        g = 10**12
        self.assertEqual(f(g, 0), 29 * 10**9 + 30)
        self.assertEqual(f(g - 1, 0), 29 * 10**9 + 30)  # ceil(28999999999.971)

    def test_negative(self):
        with self.assertRaises(ValueError):
            f(-1, 0)


if __name__ == "__main__":
    unittest.main()
