import unittest
from bank import refund

M = 2**64 - 1


class RefundTest(unittest.TestCase):
    def test_partial(self):
        self.assertEqual(refund(100, 20, 30), 50)

    def test_exact_remaining(self):
        self.assertEqual(refund(100, 60, 40), 100)

    def test_full_first(self):
        self.assertEqual(refund(100, 0, 100), 100)

    def test_over_remaining_rejected_whole(self):
        self.assertEqual(refund(100, 60, 41), 0)

    def test_zero_request(self):
        self.assertEqual(refund(100, 0, 0), 0)
        self.assertEqual(refund(0, 0, 0), 0)

    def test_nothing_left(self):
        self.assertEqual(refund(100, 100, 1), 0)

    def test_old_data_over_refunded(self):
        self.assertEqual(refund(100, 150, 1), 0)
        self.assertEqual(refund(100, 101, 0), 0)

    def test_zero_captured(self):
        self.assertEqual(refund(0, 0, 1), 0)

    def test_u64_extremes(self):
        self.assertEqual(refund(M, 0, M), M)
        self.assertEqual(refund(M, M - 1, 1), M)
        self.assertEqual(refund(M, M - 1, 2), 0)
        self.assertEqual(refund(M, M, 1), 0)
        self.assertEqual(refund(M - 1, M, M), 0)
        self.assertEqual(refund(100, 50, M), 0)

    def test_invalid_values(self):
        self.assertEqual(refund(100, 0, -1), 0)
        self.assertEqual(refund(100, -5, 10), 0)
        self.assertEqual(refund(M + 1, 0, 1), 0)


if __name__ == "__main__":
    unittest.main()
