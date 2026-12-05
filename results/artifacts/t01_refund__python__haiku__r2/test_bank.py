import unittest

from bank import refund

U64_MAX = (1 << 64) - 1


class RefundTests(unittest.TestCase):
    # Accepted refunds return the new running total.
    def test_first_partial_refund_accepted(self):
        self.assertEqual(refund(1000, 0, 400), 400)

    def test_successive_partial_refunds_accumulate(self):
        total = refund(1000, 0, 400)
        total = refund(1000, total, 350)
        self.assertEqual(total, 750)

    # Exactly the remaining amount is allowed.
    def test_refund_exactly_remaining_is_accepted(self):
        self.assertEqual(refund(1000, 600, 400), 1000)

    def test_full_refund_in_one_go_accepted(self):
        self.assertEqual(refund(1000, 0, 1000), 1000)

    def test_one_cent_refund_accepted(self):
        self.assertEqual(refund(1000, 999, 1), 1000)

    # Exceeding the remaining amount rejects the whole request (no partial fill).
    def test_one_cent_over_remaining_rejected(self):
        self.assertEqual(refund(1000, 600, 401), 0)

    def test_over_captured_on_first_refund_rejected(self):
        self.assertEqual(refund(1000, 0, 1001), 0)

    def test_oversized_request_not_clamped_to_remaining(self):
        # Must not refund the 300 that is left; reject everything.
        self.assertEqual(refund(1000, 700, 600), 0)

    # Zero refunds are a merchant bug and are rejected.
    def test_zero_request_rejected(self):
        self.assertEqual(refund(1000, 0, 0), 0)

    def test_zero_request_rejected_even_when_fully_refunded(self):
        self.assertEqual(refund(1000, 1000, 0), 0)

    def test_zero_captured_zero_request_rejected(self):
        self.assertEqual(refund(0, 0, 0), 0)

    # Zero-capture payments cannot be refunded.
    def test_positive_request_on_zero_captured_rejected(self):
        self.assertEqual(refund(0, 0, 1), 0)

    # Old rows where refunded_so_far already exceeds captured: reject anything.
    def test_over_refunded_legacy_row_rejects_new_refund(self):
        self.assertEqual(refund(1000, 1200, 1), 0)

    def test_over_refunded_legacy_row_rejects_small_refund_within_gap(self):
        self.assertEqual(refund(1000, 1001, 0), 0)

    def test_over_refunded_legacy_row_rejects_request_that_would_fit_captured(self):
        self.assertEqual(refund(1000, 1001, 1), 0)

    # Unsigned 64-bit boundaries.
    def test_u64_max_values_accepted_when_within_limit(self):
        self.assertEqual(refund(U64_MAX, U64_MAX - 10, 10), U64_MAX)

    def test_u64_max_captured_full_refund(self):
        self.assertEqual(refund(U64_MAX, 0, U64_MAX), U64_MAX)

    def test_u64_max_over_remaining_rejected(self):
        self.assertEqual(refund(U64_MAX, U64_MAX - 10, 11), 0)

    def test_u64_max_request_on_small_capture_rejected(self):
        self.assertEqual(refund(1000, 0, U64_MAX), 0)

    def test_u64_max_refunded_so_far_rejected(self):
        self.assertEqual(refund(U64_MAX, U64_MAX, 1), 0)

    # Arguments outside the unsigned 64-bit range are invalid input.
    def test_negative_request_rejected(self):
        self.assertEqual(refund(1000, 0, -1), 0)

    def test_negative_refunded_so_far_rejected(self):
        self.assertEqual(refund(1000, -5, 10), 0)

    def test_negative_captured_rejected(self):
        self.assertEqual(refund(-1000, 0, 10), 0)

    def test_request_above_u64_rejected(self):
        self.assertEqual(refund(U64_MAX + 1, 0, U64_MAX + 1), 0)

    def test_refunded_so_far_above_u64_rejected(self):
        self.assertEqual(refund(U64_MAX, U64_MAX + 1, 0), 0)

    # Non-int arguments are rejected rather than coerced.
    def test_bool_arguments_rejected(self):
        self.assertEqual(refund(True, 0, True), 0)

    def test_float_arguments_rejected(self):
        self.assertEqual(refund(1000.0, 0, 10), 0)


if __name__ == "__main__":
    unittest.main()
