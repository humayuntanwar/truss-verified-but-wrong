import unittest

from bank import settle_batch


class SettleBatchTests(unittest.TestCase):
    def test_empty_batch_returns_opening_balance(self):
        self.assertEqual(settle_batch([], [], 500), 500)

    def test_simple_debits_apply_in_order(self):
        self.assertEqual(settle_batch([1, 2], [100, 250], 1000), 650)

    def test_retry_with_same_key_and_amount_is_ignored(self):
        self.assertEqual(settle_batch([7, 7], [100, 100], 1000), 900)

    def test_retry_with_different_amount_is_still_ignored(self):
        self.assertEqual(settle_batch([7, 7], [100, 300], 1000), 900)

    def test_first_successful_request_wins(self):
        # Second request with same key is a retry of the first, so the first amount stands.
        self.assertEqual(settle_batch([7, 7], [300, 100], 1000), 700)

    def test_key_zero_is_never_deduplicated(self):
        self.assertEqual(settle_batch([0, 0, 0], [100, 100, 100], 1000), 700)

    def test_key_zero_mixed_with_keyed_requests(self):
        self.assertEqual(settle_batch([0, 5, 0, 5], [10, 20, 10, 20], 1000), 960)

    def test_declined_request_does_not_consume_key(self):
        # Balance 50: debit of 100 is declined; later same-key debit of 30 is processed fresh.
        self.assertEqual(settle_batch([9, 9], [100, 30], 50), 20)

    def test_declined_then_topped_up_retry_processed_fresh(self):
        # Declined debit of 100 on key 9; then a retry of key 9 with 40 goes through.
        self.assertEqual(settle_batch([9, 9, 9], [100, 40, 40], 50), 10)

    def test_debit_larger_than_balance_is_declined_and_balance_unchanged(self):
        self.assertEqual(settle_batch([1], [101], 100), 100)

    def test_debit_equal_to_balance_is_allowed(self):
        self.assertEqual(settle_batch([1], [100], 100), 0)

    def test_balance_never_goes_below_zero(self):
        self.assertEqual(settle_batch([1, 2, 3], [60, 60, 60], 100), 40)

    def test_declined_request_does_not_block_later_different_key(self):
        self.assertEqual(settle_batch([1, 2], [500, 10], 100), 90)

    def test_zero_amount_with_key_consumes_key(self):
        # A zero debit goes through, so a later retry with the same key is ignored.
        self.assertEqual(settle_batch([4, 4], [0, 50], 100), 100)

    def test_zero_opening_balance_declines_positive_debits(self):
        self.assertEqual(settle_batch([1, 2], [1, 0], 0), 0)

    def test_negative_amount_raises(self):
        with self.assertRaises(ValueError):
            settle_batch([1], [-5], 100)

    def test_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            settle_batch([1, 2], [5], 100)

    def test_negative_opening_balance_raises(self):
        with self.assertRaises(ValueError):
            settle_batch([], [], -1)


if __name__ == "__main__":
    unittest.main()
