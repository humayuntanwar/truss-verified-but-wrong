import unittest
from bank import within_daily_cap as f


class T(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(f([], [], 1000, 50, 0, 50), 1)
        self.assertEqual(f([], [], 1000, 51, 0, 50), 0)

    def test_exact_cap(self):
        self.assertEqual(f([100], [30], 200, 70, 0, 100), 1)
        self.assertEqual(f([100], [30], 200, 71, 0, 100), 0)

    def test_utc_boundary(self):
        # -300: local midnight is 05:00 UTC
        d = 86400 * 10
        self.assertEqual(f([d + 4 * 3600], [90], d + 6 * 3600, 20, -300, 100), 1)
        self.assertEqual(f([d + 6 * 3600], [90], d + 7 * 3600, 20, -300, 100), 0)

    def test_positive_offsets(self):
        d = 86400 * 10
        # +330: local midnight is 18:30 UTC previous day
        self.assertEqual(f([d + 18 * 3600], [90], d + 19 * 3600, 20, 330, 100), 1)
        self.assertEqual(f([d + 19 * 3600], [90], d + 20 * 3600, 20, 330, 100), 0)
        # +345
        self.assertEqual(f([d + 18 * 3600 + 14 * 60], [90], d + 18 * 3600 + 15 * 60, 20, 345, 100), 1)

    def test_unsorted_and_future(self):
        self.assertEqual(f([500, 100, 300], [40, 40, 40], 200, 30, 0, 100), 0)

    def test_early_epoch_negative_local(self):
        self.assertEqual(f([0], [90], 1800, 20, -60, 100), 0)
        self.assertEqual(f([0], [90], 3600, 20, -60, 100), 1)
        self.assertEqual(f([86400 - 1], [90], 86400, 20, 0, 100), 1)

    def test_large(self):
        big = 10**12
        self.assertEqual(f([1], [big], 2, big, 0, big), 0)
        self.assertEqual(f([], [], 4_000_000_000, big, 840, big), 1)


if __name__ == "__main__":
    unittest.main()
