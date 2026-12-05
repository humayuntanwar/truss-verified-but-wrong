import unittest

from bank import settle_batch


class SettleBatchTests(unittest.TestCase):
    def test_empty_batch_returns_opening_balance(self):
        self.assertEqual(settle_batch([], [], 100), 100)

    def test_simple_debits_apply_in_order(self):
        self.assertEqual(settle_batch([1, 2], [30, 20], 100), 50)

    def test_retry_with_same_key_is_ignored(self):
        self.assertEqual(settle_batch([7, 7], [30, 30], 100), 70)

    def test_retry_with_different_amount_is_still_ignored(self):
        self.assertEqual(settle_batch([7, 7], [30, 5], 100), 70)
        self.assertEqual(settle_batch([7, 7], [5, 30], 100), 95)

    def test_first_successful_request_wins(self):
        # the second request with key 7 is a retry of the first, even though
        # the first one's amount was different
        self.assertEqual(settle_batch([7, 3, 7], [10, 5, 99], 100), 85)

    def test_key_zero_is_never_deduplicated(self):
        self.assertEqual(settle_batch([0, 0, 0], [10, 10, 10], 100), 70)

    def test_key_zero_does_not_dedupe_nonzero_keys(self):
        # 0 -> debit, 5 -> debit, 0 -> debit, 5 -> retry ignored: 100 - 30 = 70
        self.assertEqual(settle_batch([0, 5, 0, 5], [10, 10, 10, 10], 100), 70)

    def test_declined_request_leaves_balance_unchanged(self):
        self.assertEqual(settle_batch([1], [101], 100), 100)

    def test_debit_equal_to_balance_is_allowed(self):
        self.assertEqual(settle_batch([1], [100], 100), 0)

    def test_declined_request_does_not_use_up_its_key(self):
        # first attempt declined (balance 50 < 80); after top-up the retry
        # with the same key is processed fresh
        self.assertEqual(settle_batch([9, 9], [80, 30], 50), 20)

    def test_declined_then_succeeding_retry_then_duplicate_is_ignored(self):
        # key 9: declined, then processed (balance 100 -> 20 after 80 debit),
        # then a third request with key 9 is a retry of the successful one
        self.assertEqual(settle_batch([9, 9, 9], [150, 80, 80], 100), 20)

    def test_balance_never_goes_below_zero(self):
        self.assertEqual(settle_batch([1, 2, 3], [60, 60, 60], 100), 40)

    def test_declined_key_is_not_consumed_by_other_declines(self):
        self.assertEqual(settle_batch([4, 4, 4], [500, 500, 10], 100), 90)

    def test_unknown_key_after_decline_is_processed(self):
        self.assertEqual(settle_batch([1, 2], [500, 10], 100), 90)

    def test_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            settle_batch([1, 2], [10], 100)

    def test_negative_amount_raises(self):
        with self.assertRaises(ValueError):
            settle_batch([1], [-5], 100)


if __name__ == "__main__":
    unittest.main()
