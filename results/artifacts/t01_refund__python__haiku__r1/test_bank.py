import unittest

from bank import refund

U64_MAX = 2**64 - 1


class RefundTests(unittest.TestCase):
    def test_first_partial_refund_accepted(self):
        self.assertEqual(refund(1000, 0, 300), 300)

    def test_multiple_partial_refunds_accumulate(self):
        self.assertEqual(refund(1000, 300, 200), 500)
        self.assertEqual(refund(1000, 500, 500), 1000)

    def test_refund_exactly_remaining_is_accepted(self):
        self.assertEqual(refund(1000, 999, 1), 1000)

    def test_full_refund_accepted(self):
        self.assertEqual(refund(1000, 0, 1000), 1000)

    def test_zero_request_rejected(self):
        self.assertEqual(refund(1000, 0, 0), 0)
        self.assertEqual(refund(1000, 400, 0), 0)

    def test_request_one_over_remaining_rejected(self):
        self.assertEqual(refund(1000, 999, 2), 0)

    def test_request_exceeding_remaining_rejected_not_clamped(self):
        # Must not refund the 300 that is left; reject the whole request.
        self.assertEqual(refund(1000, 700, 600), 0)

    def test_request_exceeding_captured_rejected(self):
        self.assertEqual(refund(1000, 0, 1001), 0)

    def test_already_fully_refunded_rejected(self):
        self.assertEqual(refund(1000, 1000, 1), 0)

    def test_over_refunded_legacy_row_rejects_any_refund(self):
        self.assertEqual(refund(1000, 1200, 1), 0)
        self.assertEqual(refund(1000, 1200, 0), 0)

    def test_zero_captured_rejects_refund(self):
        self.assertEqual(refund(0, 0, 1), 0)

    def test_negative_inputs_rejected(self):
        self.assertEqual(refund(-1000, 0, 100), 0)
        self.assertEqual(refund(1000, -1, 100), 0)
        self.assertEqual(refund(1000, 0, -100), 0)

    def test_inputs_above_u64_rejected(self):
        self.assertEqual(refund(U64_MAX + 1, 0, 1), 0)
        self.assertEqual(refund(U64_MAX, 0, U64_MAX + 1), 0)

    def test_u64_boundaries_work(self):
        self.assertEqual(refund(U64_MAX, 0, U64_MAX), U64_MAX)
        self.assertEqual(refund(U64_MAX, U64_MAX - 5, 5), U64_MAX)
        self.assertEqual(refund(U64_MAX, U64_MAX - 5, 6), 0)

    def test_non_int_inputs_rejected(self):
        self.assertEqual(refund(1000, 0, True), 0)
        self.assertEqual(refund(1000, 0, 1.0), 0)
        self.assertEqual(refund("1000", 0, 1), 0)


if __name__ == "__main__":
    unittest.main()
