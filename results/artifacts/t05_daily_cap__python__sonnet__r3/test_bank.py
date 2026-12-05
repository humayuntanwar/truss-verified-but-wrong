import unittest
from bank import within_daily_cap as f


class T(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(f([], [], 1000, 50, 0, 50), 1)
        self.assertEqual(f([], [], 1000, 51, 0, 50), 0)

    def test_exact_cap(self):
        self.assertEqual(f([100], [60], 200, 40, 0, 100), 1)
        self.assertEqual(f([100], [60], 200, 41, 0, 100), 0)

    def test_unsorted(self):
        self.assertEqual(f([500, 100, 300], [10, 20, 30], 400, 41, 0, 100), 0)
        self.assertEqual(f([500, 100, 300], [10, 20, 30], 400, 40, 0, 100), 1)

    def test_utc_day_boundary_negative(self):
        # NY -300: UTC 0 is 19:00 the previous local day; 05:00 UTC is local midnight
        self.assertEqual(f([5 * 3600], [90], 86400 - 1, 20, -300, 100), 0)
        # 05:00 UTC is local midnight: new local day
        self.assertEqual(f([5 * 3600 - 1], [90], 5 * 3600, 20, -300, 100), 1)

    def test_positive_offsets(self):
        # India +330: local midnight at 18:30 UTC
        m = 18 * 3600 + 30 * 60
        self.assertEqual(f([m - 1], [90], m, 20, 330, 100), 1)
        self.assertEqual(f([m], [90], m + 3600, 20, 330, 100), 0)
        # Nepal +345
        m = 18 * 3600 + 15 * 60
        self.assertEqual(f([m - 1], [90], m, 20, 345, 100), 1)
        self.assertEqual(f([m], [90], m + 5, 20, 345, 100), 0)

    def test_same_utc_day_different_local(self):
        self.assertEqual(f([3600], [90], 20 * 3600, 20, 330, 100), 1)

    def test_large(self):
        self.assertEqual(f([4000000000], [10**12], 4000000000, 0, 0, 10**12), 1)
        self.assertEqual(f([0], [10**12], 0, 1, -840, 10**12), 0)


unittest.main() if __name__ == "__main__" else None
