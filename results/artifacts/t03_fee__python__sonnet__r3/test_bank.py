import unittest
from bank import processing_fee as f


class T(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(f(10000, 0), 320)

    def test_rounds_up(self):
        # 2.9% of 1001 = 29.029 -> 30, +30 = 60
        self.assertEqual(f(1001, 0), 60)
        self.assertEqual(f(2000, 0), 88)

    def test_discount_ignored(self):
        self.assertEqual(f(10000, 5000), 320)
        self.assertEqual(f(10000, 10000), 320)

    def test_minimum(self):
        self.assertEqual(f(100, 0), 50)   # 3+30=33 -> 50
        self.assertEqual(f(600, 0), 50)   # 18+30=48 -> 50
        self.assertEqual(f(690, 0), 51)
        
    def test_cap_at_gross(self):
        self.assertEqual(f(10, 0), 10)
        self.assertEqual(f(49, 5), 49)
        self.assertEqual(f(0, 0), 0)
        self.assertEqual(f(50, 0), 50)

    def test_large_exact(self):
        g = 10**12
        self.assertEqual(f(g, 0), 29 * 10**9 + 30)


if __name__ == "__main__":
    unittest.main()
