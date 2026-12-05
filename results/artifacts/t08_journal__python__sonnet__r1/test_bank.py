import unittest
from bank import journal_is_valid as v

M = 2**63 - 1


class T(unittest.TestCase):
    def test_ok(self):
        self.assertEqual(v([1, 2], [100, -100]), 1)

    def test_too_few(self):
        self.assertEqual(v([], []), 0)
        self.assertEqual(v([1], [0]), 0)

    def test_zero_amount(self):
        self.assertEqual(v([1, 2, 3], [100, -100, 0]), 0)

    def test_unbalanced(self):
        self.assertEqual(v([1, 2], [100, -99]), 0)

    def test_suspense(self):
        self.assertEqual(v([0, 2], [100, -100]), 0)

    def test_same_account_both_sides(self):
        self.assertEqual(v([1, 1, 2], [300, -100, -200]), 0)

    def test_same_side_repeat(self):
        self.assertEqual(v([1, 1, 2], [100, 100, -200]), 1)

    def test_no_wraparound(self):
        # sums to 2**64 -> would wrap to 0 in int64
        self.assertEqual(v([1, 2, 3], [M, M, -(2**63)]), 0)
        self.assertEqual(v([1, 2, 3, 4], [M, 1, -M, -1]), 1)
        self.assertEqual(v([1, 2], [M, -M]), 1)
        self.assertEqual(v([1, 2, 3, 4, 5], [M, M, 2, -M, -M]), 0)

    def test_wrap_to_zero(self):
        self.assertEqual(v([1, 2, 3], [2**63 - 1, 2**63 - 1, -2]), 0)

    def test_mismatch(self):
        self.assertEqual(v([1, 2], [5]), 0)


if __name__ == "__main__":
    unittest.main()
