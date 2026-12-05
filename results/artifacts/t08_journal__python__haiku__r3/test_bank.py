import unittest

from bank import journal_is_valid

INT64_MAX = 2**63 - 1
INT64_MIN = -(2**63)


class JournalIsValidTests(unittest.TestCase):
    # Rule: at least two lines.
    def test_balanced_two_line_entry_is_valid(self):
        self.assertEqual(journal_is_valid([1, 2], [100, -100]), 1)

    def test_fewer_than_two_lines_is_invalid(self):
        self.assertEqual(journal_is_valid([], []), 0)
        self.assertEqual(journal_is_valid([1], [100]), 0)

    def test_mismatched_lengths_are_invalid(self):
        self.assertEqual(journal_is_valid([1, 2], [100]), 0)
        self.assertEqual(journal_is_valid([1], [100, -100]), 0)

    # Rule: no zero-amount lines.
    def test_zero_amount_line_is_invalid(self):
        self.assertEqual(journal_is_valid([1, 2, 3], [100, -100, 0]), 0)
        self.assertEqual(journal_is_valid([1, 2], [0, 0]), 0)

    # Rule: debits must equal credits exactly.
    def test_balanced_multi_line_entry_is_valid(self):
        self.assertEqual(journal_is_valid([1, 2, 3], [60, 40, -100]), 1)

    def test_unbalanced_entry_is_invalid(self):
        self.assertEqual(journal_is_valid([1, 2], [100, -99]), 0)
        self.assertEqual(journal_is_valid([1, 2], [100, 100]), 0)

    # Rule: account 0 is suspense and cannot be posted to.
    def test_suspense_account_cannot_be_posted_to(self):
        self.assertEqual(journal_is_valid([0, 2], [100, -100]), 0)
        self.assertEqual(journal_is_valid([1, 0], [-100, 100]), 0)
        self.assertEqual(journal_is_valid([1, 2, 0], [60, 40, -100]), 0)

    # Rule: an account cannot be on both sides of one entry.
    def test_account_on_both_sides_is_invalid(self):
        self.assertEqual(journal_is_valid([1, 1, 2], [100, -50, -50]), 0)
        self.assertEqual(journal_is_valid([1, 2, 1], [100, -100, 0]), 0)
        self.assertEqual(journal_is_valid([1, 2, 1, 3], [100, -50, -50, 0]), 0)

    def test_same_account_on_same_side_is_valid(self):
        self.assertEqual(journal_is_valid([1, 1, 2], [60, 40, -100]), 1)
        self.assertEqual(journal_is_valid([1, 2, 2], [100, -60, -40]), 1)

    # Rule: exact arithmetic over signed 64-bit amounts, no wraparound.
    def test_exact_balance_at_int64_limits(self):
        self.assertEqual(journal_is_valid([1, 2], [INT64_MAX, -INT64_MAX]), 1)
        self.assertEqual(journal_is_valid([1, 2, 3], [INT64_MIN, INT64_MAX, 1]), 1)

    def test_sum_that_wraps_in_int64_is_not_treated_as_zero(self):
        # 3 * (2**63 - 1) + 2 == 2**64 + 1 wraps close to zero in int64; must be invalid.
        self.assertEqual(journal_is_valid([1, 2, 3, 4], [INT64_MAX] * 3 + [2]), 0)
        # True sum is 1 (nonzero), even though the last amount is near the int64 floor.
        self.assertEqual(journal_is_valid([1, 2, 3], [INT64_MAX, INT64_MAX, -(2 * INT64_MAX) + 1]), 0)
        # True sum is 2**64 (not 0), so a 64-bit wrapping sum would wrongly report balance.
        self.assertEqual(journal_is_valid([1, 2, 3], [INT64_MAX, INT64_MAX, 2]), 0)

    def test_amount_outside_int64_is_invalid(self):
        self.assertEqual(journal_is_valid([1, 2], [2**63, -(2**63)]), 0)
        self.assertEqual(journal_is_valid([1, 2], [2**64, -(2**64)]), 0)

    # Rule: at most 1,000 lines.
    def test_maximum_line_count_is_allowed(self):
        n = 1000
        accounts = list(range(1, n + 1))
        amounts = [1] * (n - 1) + [-(n - 1)]
        self.assertEqual(journal_is_valid(accounts, amounts), 1)

    def test_more_than_maximum_line_count_is_invalid(self):
        n = 1001
        accounts = list(range(1, n + 1))
        amounts = [1] * (n - 1) + [-(n - 1)]
        self.assertEqual(journal_is_valid(accounts, amounts), 0)


if __name__ == "__main__":
    unittest.main()
