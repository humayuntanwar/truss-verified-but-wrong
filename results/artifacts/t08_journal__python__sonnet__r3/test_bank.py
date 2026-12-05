import unittest
from bank import journal_is_valid as v

MAX = 2**63 - 1
MIN = -2**63

class T(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(v([1, 2], [100, -100]), 1)
        self.assertEqual(v([1, 2, 3], [60, 40, -100]), 1)
        self.assertEqual(v([1, 1, 2], [5, 5, -10]), 1)  # same side repeat

    def test_too_few(self):
        self.assertEqual(v([], []), 0)
        self.assertEqual(v([1], [0]), 0)

    def test_zero_amount(self):
        self.assertEqual(v([1, 2, 3], [100, -100, 0]), 0)

    def test_unbalanced(self):
        self.assertEqual(v([1, 2], [100, -99]), 0)

    def test_suspense(self):
        self.assertEqual(v([0, 2], [100, -100]), 0)
        self.assertEqual(v([1, 0], [100, -100]), 0)

    def test_both_sides(self):
        self.assertEqual(v([1, 2, 1], [100, -50, -50]), 0)

    def test_no_wraparound(self):
        self.assertEqual(v([1, 2, 3], [MAX, MAX, 2], ), 0)
        self.assertEqual(v([1, 2, 3, 4], [MAX, MAX, MIN, MIN], ), 0)
        self.assertEqual(v([1, 2, 3], [MAX, MIN, 1], ), 1)
        self.assertEqual(v([1, 2, 3], [MAX, MIN, -1], ), 0)
        self.assertEqual(v([1, 2, 3], [MAX, -MAX + 1, -1], ), 1)
        # sums to 2**64 -> would wrap to 0 in int64
        self.assertEqual(v([1, 2, 3, 4], [MAX, MAX, 1, 1], ), 0)
        self.assertEqual(v([1, 2], [MIN, MAX]), 0)

    def test_mismatch(self):
        self.assertEqual(v([1, 2], [5]), 0)

    def test_large(self):
        self.assertEqual(v(list(range(1, 1001)), [1] * 500 + [-1] * 500), 1)

if __name__ == "__main__":
    unittest.main()
