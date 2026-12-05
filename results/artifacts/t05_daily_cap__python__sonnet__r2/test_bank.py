import unittest
from bank import within_daily_cap as f


class T(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(f([], [], 100, 50, 0, 50), 1)
        self.assertEqual(f([], [], 100, 51, 0, 50), 0)

    def test_exact_cap(self):
        self.assertEqual(f([10], [60], 20, 40, 0, 100), 1)
        self.assertEqual(f([10], [60], 20, 41, 0, 100), 0)

    def test_unsorted_and_after(self):
        self.assertEqual(f([50000, 100, 3000], [30, 30, 30], 2000, 20, 0, 100), 0)

    def test_utc_vs_local_day(self):
        # NY -300: 03:00 UTC day1 is previous local day
        t_prev = 86400 + 3 * 3600
        new = 86400 + 12 * 3600
        self.assertEqual(f([t_prev], [90], new, 50, -300, 100), 1)
        self.assertEqual(f([t_prev], [90], new, 50, 0, 100), 0)

    def test_positive_offsets(self):
        # India +330: 18:30 UTC is local midnight
        mid = 86400 + 18 * 3600 + 1800
        self.assertEqual(f([mid - 1], [90], mid, 50, 330, 100), 1)
        self.assertEqual(f([mid], [90], mid + 10, 50, 330, 100), 0)
        # Nepal +345
        mid = 86400 + 18 * 3600 + 900
        self.assertEqual(f([mid - 1], [90], mid, 50, 345, 100), 1)
        self.assertEqual(f([mid], [90], mid, 50, 345, 100), 0)

    def test_negative_local_day_near_zero(self):
        # offset -60: local day -1 ends at UTC 3600
        self.assertEqual(f([0], [90], 3599, 50, -60, 100), 0)
        self.assertEqual(f([0], [90], 3600, 50, -60, 100), 1)

    def test_large(self):
        big = 10**12
        self.assertEqual(f([5], [big], 6, big, 0, big), 0)
        self.assertEqual(f([], [], 4_000_000_000, big, 840, big), 1)


unittest.main() if __name__ == "__main__" else None
