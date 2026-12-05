import unittest

from bank import U64_MAX, refund


class RefundTests(unittest.TestCase):
    def test_first_partial_refund_accepted(self):
        self.assertEqual(refund(1000, 0, 400), 400)

    def test_several_partial_refunds_accumulate(self):
        total = refund(1000, 0, 300)
        self.assertEqual(total, 300)
        total = refund(1000, total, 500)
        self.assertEqual(total, 800)

    def test_refund_exactly_remaining_is_accepted(self):
        self.assertEqual(refund(1000, 600, 400), 1000)

    def test_full_refund_accepted(self):
        self.assertEqual(refund(1000, 0, 1000), 1000)

    def test_one_cent_over_remaining_rejected(self):
        self.assertEqual(refund(1000, 600, 401), 0)

    def test_request_larger_than_remaining_rejected_not_capped(self):
        # Must not refund "what's left"; the whole request is rejected.
        self.assertEqual(refund(1000, 900, 500), 0)

    def test_refund_after_fully_refunded_rejected(self):
        self.assertEqual(refund(1000, 1000, 1), 0)

    def test_zero_request_rejected(self):
        self.assertEqual(refund(1000, 0, 0), 0)
        self.assertEqual(refund(1000, 500, 0), 0)

    def test_zero_captured_rejects_any_refund(self):
        self.assertEqual(refund(0, 0, 1), 0)

    def test_zero_captured_zero_request_rejected(self):
        self.assertEqual(refund(0, 0, 0), 0)

    def test_legacy_row_over_refunded_rejects_new_refund(self):
        # refunded_so_far > captured in old data: reject any new refund.
        self.assertEqual(refund(1000, 1200, 1), 0)
        self.assertEqual(refund(1000, 1200, 0), 0)

    def test_legacy_row_refunded_equal_captured_rejects(self):
        self.assertEqual(refund(1000, 1000, 1), 0)

    def test_max_u64_values_no_overflow(self):
        self.assertEqual(refund(U64_MAX, 0, U64_MAX), U64_MAX)
        self.assertEqual(refund(U64_MAX, U64_MAX - 5, 5), U64_MAX)
        self.assertEqual(refund(U64_MAX, U64_MAX - 5, 6), 0)

    def test_max_u64_request_on_small_payment_rejected(self):
        self.assertEqual(refund(1000, 0, U64_MAX), 0)

    def test_out_of_range_inputs_rejected(self):
        self.assertEqual(refund(-1, 0, 1), 0)
        self.assertEqual(refund(1000, -1, 1), 0)
        self.assertEqual(refund(1000, 0, -1), 0)
        self.assertEqual(refund(U64_MAX + 1, 0, 1), 0)
        self.assertEqual(refund(1000, 0, U64_MAX + 1), 0)


if __name__ == "__main__":
    unittest.main()
