import unittest

from bank import journal_is_valid


class JournalIsValidTests(unittest.TestCase):
    def test_simple_balanced_entry_is_valid(self):
        self.assertEqual(journal_is_valid([10, 20], [100, -100]), 1)

    def test_multi_line_balanced_entry_is_valid(self):
        self.assertEqual(journal_is_valid([1, 2, 3], [50, 30, -80]), 1)

    def test_same_side_repeated_account_is_valid(self):
        self.assertEqual(journal_is_valid([1, 1, 2], [10, 20, -30]), 1)

    def test_fewer_than_two_lines_is_invalid(self):
        self.assertEqual(journal_is_valid([], []), 0)
        self.assertEqual(journal_is_valid([1], [0]), 0)
        self.assertEqual(journal_is_valid([1], [100]), 0)

    def test_exactly_two_lines_is_minimum(self):
        self.assertEqual(journal_is_valid([1, 2], [5, -5]), 1)

    def test_zero_amount_line_is_invalid(self):
        self.assertEqual(journal_is_valid([1, 2, 3], [100, -100, 0]), 0)

    def test_unbalanced_entry_is_invalid(self):
        self.assertEqual(journal_is_valid([1, 2], [100, -99]), 0)

    def test_all_debits_is_invalid(self):
        self.assertEqual(journal_is_valid([1, 2], [100, 100]), 0)

    def test_suspense_account_is_invalid(self):
        self.assertEqual(journal_is_valid([0, 2], [100, -100]), 0)
        self.assertEqual(journal_is_valid([1, 0], [-100, 100]), 0)

    def test_account_on_both_sides_is_invalid(self):
        self.assertEqual(journal_is_valid([1, 1], [100, -100]), 0)
        self.assertEqual(journal_is_valid([1, 2, 1], [100, -50, -50]), 0)

    def test_same_account_on_same_side_twice_is_valid(self):
        self.assertEqual(journal_is_valid([7, 7, 8], [40, 60, -100]), 1)

    def test_sum_is_exact_at_int64_extremes(self):
        big = 2**63 - 1
        self.assertEqual(journal_is_valid([1, 2], [big, -big]), 1)
        self.assertEqual(journal_is_valid([1, 2], [big, -big + 1]), 0)
        self.assertEqual(journal_is_valid([1, 2, 3], [-(2**63), big, 1]), 1)

    def test_no_wraparound_when_exact_sum_is_multiple_of_2_64(self):
        big = 2**63 - 1
        # Debits sum to 2**65, credits to -2**64: exact total is 2**64, which a
        # wrapping 64-bit accumulator would see as 0.
        debits = [big, big, 2, big, big, 2]
        credits = [-big, -big, -2]
        accounts = list(range(1, len(debits) + len(credits) + 1))
        self.assertEqual(journal_is_valid(accounts, debits + credits), 0)
        # Balanced version of the same shape is valid.
        credits_balanced = [-big, -big, -2, -big, -big, -2]
        accounts = list(range(1, len(debits) + len(credits_balanced) + 1))
        self.assertEqual(journal_is_valid(accounts, debits + credits_balanced), 1)

    def test_amount_outside_int64_is_invalid(self):
        too_big = 2**63
        self.assertEqual(journal_is_valid([1, 2, 3], [too_big, -too_big, 0]), 0)
        self.assertEqual(journal_is_valid([1, 2], [too_big, -too_big]), 0)
        self.assertEqual(journal_is_valid([1, 2], [-(2**63) - 1, 2**63 + 1]), 0)

    def test_int64_min_amount_is_accepted(self):
        self.assertEqual(journal_is_valid([1, 2, 3], [-(2**63), 2**62, 2**62]), 1)
        self.assertEqual(journal_is_valid([1, 2], [-(2**63), 2**63 - 1]), 0)

    def test_line_limit_is_1000(self):
        accounts = list(range(1, 1001))
        amounts = [1] * 999 + [-999]
        self.assertEqual(len(amounts), 1000)
        self.assertEqual(journal_is_valid(accounts, amounts), 1)

    def test_more_than_1000_lines_is_invalid(self):
        accounts = list(range(1, 1002))
        amounts = [1] * 1000 + [-1000]
        self.assertEqual(len(amounts), 1001)
        self.assertEqual(journal_is_valid(accounts, amounts), 0)

    def test_mismatched_lengths_is_invalid(self):
        self.assertEqual(journal_is_valid([1, 2, 3], [100, -100]), 0)


if __name__ == "__main__":
    unittest.main()
