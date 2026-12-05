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
        self.assertEqual(v([1, 2, 1], [100, -50, -50]), 0)

    def test_same_side_repeat(self):
        self.assertEqual(v([1, 1, 2], [50, 50, -100]), 1)

    def test_no_wraparound(self):
        self.assertEqual(v([1, 2, 3], [M, M, -M]), 0)
        self.assertEqual(v([1, 2, 3, 4], [M, M, -M, -M]), 1)
        self.assertEqual(v([1, 2, 3], [M, M, 2], ), 0)
        self.assertEqual(v([1, 2, 3], [-M - 1, -M - 1, 2**64 - 2]), 0)  # out of range

    def test_limits(self):
        n = 1000
        self.assertEqual(v(list(range(1, n + 1)), [1, -1] * (n // 2)), 1)
        self.assertEqual(v(list(range(1, n + 2)), [1, -1] * (n // 2) + [0]), 0)

    def test_length_mismatch(self):
        self.assertEqual(v([1, 2, 3], [1, -1]), 0)


if __name__ == "__main__":
    unittest.main()
