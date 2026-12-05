import unittest
from bank import refund

M = 2**64 - 1


class T(unittest.TestCase):
    def test_ok(self):
        self.assertEqual(refund(100, 0, 50), 50)
        self.assertEqual(refund(100, 50, 30), 80)

    def test_exact_remaining(self):
        self.assertEqual(refund(100, 60, 40), 100)

    def test_over(self):
        self.assertEqual(refund(100, 60, 41), 0)
        self.assertEqual(refund(100, 0, 101), 0)

    def test_zero(self):
        self.assertEqual(refund(100, 0, 0), 0)
        self.assertEqual(refund(100, 100, 0), 0)

    def test_fully_refunded(self):
        self.assertEqual(refund(100, 100, 1), 0)

    def test_legacy_over_refunded(self):
        self.assertEqual(refund(100, 150, 1), 0)
        self.assertEqual(refund(100, 150, 0), 0)

    def test_u64_extremes(self):
        self.assertEqual(refund(M, 0, M), M)
        self.assertEqual(refund(M, 1, M), 0)
        self.assertEqual(refund(M, M, 1), 0)
        self.assertEqual(refund(M, M - 1, 1), M)
        self.assertEqual(refund(100, 1, M), 0)  # no overflow wraparound
        self.assertEqual(refund(0, 0, 1), 0)

    def test_negative_rejected(self):
        self.assertEqual(refund(100, 0, -5), 0)
        self.assertEqual(refund(100, -1, 5), 0)


if __name__ == "__main__":
    unittest.main()
