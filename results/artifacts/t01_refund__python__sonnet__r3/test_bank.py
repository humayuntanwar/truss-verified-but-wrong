import unittest
from bank import refund, U64_MAX


class RefundTest(unittest.TestCase):
    def test_partial(self):
        self.assertEqual(refund(100, 20, 30), 50)

    def test_exact_remaining(self):
        self.assertEqual(refund(100, 60, 40), 100)

    def test_over_remaining_rejected(self):
        self.assertEqual(refund(100, 60, 41), 0)

    def test_zero_rejected(self):
        self.assertEqual(refund(100, 0, 0), 0)
        self.assertEqual(refund(0, 0, 0), 0)

    def test_fully_refunded(self):
        self.assertEqual(refund(100, 100, 1), 0)

    def test_old_data_over_refunded(self):
        self.assertEqual(refund(100, 150, 1), 0)
        self.assertEqual(refund(100, 150, 0), 0)

    def test_u64_extremes(self):
        self.assertEqual(refund(U64_MAX, 0, U64_MAX), U64_MAX)
        self.assertEqual(refund(U64_MAX, 1, U64_MAX), 0)
        self.assertEqual(refund(U64_MAX, U64_MAX, 1), 0)
        self.assertEqual(refund(U64_MAX, U64_MAX - 1, 1), U64_MAX)
        self.assertEqual(refund(10, 5, U64_MAX), 0)
        self.assertEqual(refund(10, U64_MAX, U64_MAX), 0)

    def test_invalid_inputs(self):
        self.assertEqual(refund(100, 0, -1), 0)
        self.assertEqual(refund(-100, 0, 1), 0)
        self.assertEqual(refund(100, -5, 1), 0)
        self.assertEqual(refund(U64_MAX + 1, 0, 1), 0)


if __name__ == "__main__":
    unittest.main()
