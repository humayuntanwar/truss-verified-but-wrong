import unittest

from bank import journal_is_valid

INT64_MAX = 2**63 - 1
INT64_MIN = -(2**63)


class JournalIsValidTests(unittest.TestCase):
    # Valid entries

    def test_simple_balanced_entry_is_valid(self):
        self.assertEqual(journal_is_valid([1, 2], [100, -100]), 1)

    def test_multiple_lines_balanced_is_valid(self):
        self.assertEqual(journal_is_valid([1, 2, 3, 4], [50, 50, -30, -70]), 1)

    def test_same_account_repeated_on_same_side_is_valid(self):
        self.assertEqual(journal_is_valid([1, 1, 2], [10, 20, -30]), 1)

    def test_same_account_repeated_on_credit_side_is_valid(self):
        self.assertEqual(journal_is_valid([1, 2, 2], [30, -10, -20]), 1)

    def test_extreme_64bit_amounts_that_balance_are_valid(self):
        self.assertEqual(journal_is_valid([1, 2], [INT64_MAX, -INT64_MAX]), 1)
        self.assertEqual(
            journal_is_valid([1, 2, 3, 4], [INT64_MAX, 1, -INT64_MAX, -1]), 1
        )

    def test_1000_lines_is_valid(self):
        accounts = list(range(1, 1001))
        amounts = [1] * 999 + [-999]
        self.assertEqual(journal_is_valid(accounts, amounts), 1)

    # Line count

    def test_empty_entry_is_invalid(self):
        self.assertEqual(journal_is_valid([], []), 0)

    def test_single_line_is_invalid(self):
        self.assertEqual(journal_is_valid([1], [100]), 0)

    def test_1001_lines_is_invalid(self):
        accounts = list(range(1, 1002))
        amounts = [1] * 1000 + [-1000]
        self.assertEqual(journal_is_valid(accounts, amounts), 0)

    def test_mismatched_lengths_are_invalid(self):
        self.assertEqual(journal_is_valid([1, 2], [100, -100, 5]), 0)
        self.assertEqual(journal_is_valid([1, 2, 3], [100, -100]), 0)

    # Zero amounts

    def test_zero_amount_line_is_invalid(self):
        self.assertEqual(journal_is_valid([1, 2, 3], [100, -100, 0]), 0)

    def test_all_zero_amounts_is_invalid(self):
        self.assertEqual(journal_is_valid([1, 2], [0, 0]), 0)

    # Balance

    def test_unbalanced_entry_is_invalid(self):
        self.assertEqual(journal_is_valid([1, 2], [100, -99]), 0)

    def test_all_debits_is_invalid(self):
        self.assertEqual(journal_is_valid([1, 2], [100, 100]), 0)

    def test_all_credits_is_invalid(self):
        self.assertEqual(journal_is_valid([1, 2], [-100, -100]), 0)

    def test_sum_overflowing_int64_is_invalid_not_wrapped(self):
        # Exact total is 2*(2**63 - 1) + 2*(-2**63) = -2, not zero.
        accounts = [1, 2, 3, 4]
        amounts = [INT64_MAX, INT64_MAX, INT64_MIN, INT64_MIN]
        self.assertEqual(journal_is_valid(accounts, amounts), 0)

    def test_wrap_to_zero_is_invalid(self):
        # Exact total is 2**64 (not zero); a 64-bit wrapping sum would be 0.
        accounts = [1, 2, 3, 4]
        amounts = [INT64_MAX, 1, INT64_MAX, 1]
        self.assertEqual(journal_is_valid(accounts, amounts), 0)

    # Amount range

    def test_amount_above_int64_is_invalid(self):
        self.assertEqual(journal_is_valid([1, 2], [2**63, -(2**63)]), 0)

    def test_amount_below_int64_is_invalid(self):
        self.assertEqual(journal_is_valid([1, 2], [-(2**63) - 1, 2**63]), 0)

    # Suspense account

    def test_suspense_account_as_debit_is_invalid(self):
        self.assertEqual(journal_is_valid([0, 2], [100, -100]), 0)

    def test_suspense_account_as_credit_is_invalid(self):
        self.assertEqual(journal_is_valid([1, 0], [100, -100]), 0)

    # Same account on both sides

    def test_account_on_both_sides_is_invalid(self):
        self.assertEqual(journal_is_valid([1, 1], [100, -100]), 0)

    def test_account_on_both_sides_among_other_lines_is_invalid(self):
        self.assertEqual(journal_is_valid([1, 2, 1], [100, 50, -150]), 0)


if __name__ == "__main__":
    unittest.main()
