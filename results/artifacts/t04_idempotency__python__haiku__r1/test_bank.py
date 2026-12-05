import unittest

from bank import settle_batch


class SettleBatchTests(unittest.TestCase):
    def test_empty_batch_returns_opening_balance(self):
        self.assertEqual(settle_batch([], [], 100), 100)

    def test_simple_debits_apply_in_order(self):
        self.assertEqual(settle_batch([1, 2], [30, 20], 100), 50)

    def test_retry_with_same_key_and_amount_is_ignored(self):
        self.assertEqual(settle_batch([7, 7], [30, 30], 100), 70)

    def test_retry_with_different_amount_is_still_ignored(self):
        self.assertEqual(settle_batch([7, 7], [30, 5], 100), 70)

    def test_first_successful_request_wins(self):
        self.assertEqual(settle_batch([7, 7, 7], [10, 20, 30], 100), 90)

    def test_key_zero_is_never_deduplicated(self):
        self.assertEqual(settle_batch([0, 0, 0], [10, 10, 10], 100), 70)

    def test_declined_request_does_not_consume_key(self):
        # key 5 for 50 is declined at balance 10; the later key-5 request is fresh.
        self.assertEqual(settle_batch([5, 5], [50, 8], 10), 2)

    def test_declined_then_retry_succeeds_only_once(self):
        # first key-5 request declined; second goes through; third is a retry.
        self.assertEqual(settle_batch([5, 5, 5], [50, 8, 8], 10), 2)

    def test_debit_larger_than_balance_is_declined(self):
        self.assertEqual(settle_batch([1], [101], 100), 100)

    def test_debit_equal_to_balance_is_allowed(self):
        self.assertEqual(settle_batch([1], [100], 100), 0)

    def test_balance_never_goes_negative(self):
        self.assertEqual(settle_batch([1, 2, 3], [60, 60, 60], 100), 40)

    def test_declined_other_key_does_not_affect_settled_retry(self):
        # key 1 settles (100 -> 60); key 2 for 90 declined; key-1 retry ignored.
        self.assertEqual(settle_batch([1, 2, 1], [40, 90, 40], 100), 60)

    def test_mismatched_lengths_raise(self):
        with self.assertRaises(ValueError):
            settle_batch([1, 2], [10], 100)

    def test_negative_amount_raises(self):
        with self.assertRaises(ValueError):
            settle_batch([1], [-5], 100)


if __name__ == "__main__":
    unittest.main()
