import unittest
from bank import convert_with_quote as c


class T(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(c(10000, 1084512, 100, 100, 10), 10845)

    def test_round_down(self):
        self.assertEqual(c(1, 1999999, 0, 0, 5), 1)
        self.assertEqual(c(1, 999999, 0, 1, 5), 0)

    def test_expiry_boundary(self):
        self.assertEqual(c(100, 1000000, 100, 109, 10), 100)
        self.assertEqual(c(100, 1000000, 100, 110, 10), 0)

    def test_skew(self):
        self.assertEqual(c(100, 1000000, 100, 99, 10), 0)

    def test_zero_ttl(self):
        self.assertEqual(c(100, 1000000, 100, 100, 0), 0)

    def test_large(self):
        self.assertEqual(c(10**10, 10**9, 0, 0, 1), 10**13)
        self.assertEqual(c(10**10, 10**9, 4*10**9, 4*10**9, 4*10**9), 10**13)


if __name__ == "__main__":
    unittest.main()
