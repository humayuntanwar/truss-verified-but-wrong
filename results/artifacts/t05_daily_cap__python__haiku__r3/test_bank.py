import unittest

from bank import within_daily_cap

UTC = 0
NY = -300      # New York, winter
INDIA = 330    # UTC+05:30
NEPAL = 345    # UTC+05:45

# 2026-12-05 00:00:00 UTC
DAY0 = 1796428800


class TestWithinDailyCap(unittest.TestCase):
    def test_empty_history_within_cap(self):
        self.assertEqual(within_daily_cap([], [], DAY0 + 100, 500, UTC, 1000), 1)

    def test_empty_history_over_cap(self):
        self.assertEqual(within_daily_cap([], [], DAY0 + 100, 1001, UTC, 1000), 0)

    def test_exactly_at_cap_is_allowed(self):
        self.assertEqual(within_daily_cap([DAY0 + 1], [600], DAY0 + 2, 400, UTC, 1000), 1)

    def test_one_cent_over_cap_is_declined(self):
        self.assertEqual(within_daily_cap([DAY0 + 1], [600], DAY0 + 2, 401, UTC, 1000), 0)

    def test_sums_same_day_spends(self):
        times = [DAY0 + 10, DAY0 + 20, DAY0 + 30]
        amounts = [100, 200, 300]
        self.assertEqual(within_daily_cap(times, amounts, DAY0 + 40, 400, UTC, 1000), 1)
        self.assertEqual(within_daily_cap(times, amounts, DAY0 + 40, 401, UTC, 1000), 0)

    def test_unsorted_times_all_counted(self):
        times = [DAY0 + 500, DAY0 + 5, DAY0 + 300]
        amounts = [100, 200, 300]
        self.assertEqual(within_daily_cap(times, amounts, DAY0 + 600, 400, UTC, 1000), 1)
        self.assertEqual(within_daily_cap(times, amounts, DAY0 + 600, 401, UTC, 1000), 0)

    def test_previous_utc_day_not_counted_when_utc(self):
        times = [DAY0 - 1]  # 23:59:59 UTC the previous day
        self.assertEqual(within_daily_cap(times, [900], DAY0 + 1, 100, UTC, 100), 1)

    def test_next_day_spends_not_counted(self):
        # A spend on the following local day must not count against today.
        times = [DAY0 + 86400 + 5]
        self.assertEqual(within_daily_cap(times, [900], DAY0 + 10, 100, UTC, 100), 1)

    def test_midnight_boundary_utc(self):
        # Last second of day 0 vs first second of day 1 in UTC
        times = [DAY0 + 86399]
        self.assertEqual(within_daily_cap(times, [900], DAY0 + 86400, 100, UTC, 100), 1)
        self.assertEqual(within_daily_cap(times, [900], DAY0 + 86399 - 1, 100, UTC, 100), 0)

    def test_new_york_local_day_differs_from_utc_day(self):
        # NY midnight is 05:00 UTC (UTC-5 in winter).
        earlier = DAY0 + 4 * 3600 + 59 * 60   # 2026-12-05 04:59 UTC = 23:59 NY Dec 4
        new = DAY0 + 5 * 3600                 # 2026-12-05 05:00 UTC = 00:00 NY Dec 5
        # Different NY days -> earlier spend not counted.
        self.assertEqual(within_daily_cap([earlier], [900], new, 100, NY, 100), 1)
        # Same UTC day would have counted it; confirm the UTC answer differs.
        self.assertEqual(within_daily_cap([earlier], [900], new, 100, UTC, 100), 0)

    def test_new_york_same_local_day_counts(self):
        # Two spends both on NY Dec 4 (UTC Dec 4 evening / Dec 5 early hours).
        earlier = DAY0 + 2 * 3600             # 2026-12-05 02:00 UTC = 21:00 NY Dec 4
        new = DAY0 + 4 * 3600                 # 2026-12-05 04:00 UTC = 23:00 NY Dec 4
        self.assertEqual(within_daily_cap([earlier], [600], new, 401, NY, 1000), 0)
        self.assertEqual(within_daily_cap([earlier], [600], new, 400, NY, 1000), 1)

    def test_india_offset_day_boundary(self):
        # +05:30: IST midnight is 18:30 UTC (5h30m before UTC midnight).
        local_midnight = DAY0 - (5 * 3600 + 30 * 60)  # 2026-12-04 18:30 UTC = 00:00 IST Dec 5
        # 18:29:59 UTC = 23:59:59 IST Dec 4 (previous local day): not counted.
        self.assertEqual(within_daily_cap([local_midnight - 1], [900], local_midnight, 100, INDIA, 100), 1)
        # 18:30:01 UTC = 00:00:01 IST Dec 5 (same local day): counted.
        self.assertEqual(within_daily_cap([local_midnight + 1], [900], local_midnight + 60, 100, INDIA, 100), 0)

    def test_nepal_offset_quarter_hour(self):
        # +05:45: local midnight is 18:15 UTC.
        midnight_local = DAY0 - (5 * 3600 + 45 * 60)  # 2026-12-04 18:15 UTC
        before = midnight_local - 1
        after = midnight_local
        self.assertEqual(within_daily_cap([before], [900], after, 100, NEPAL, 100), 1)
        self.assertEqual(within_daily_cap([after + 10], [900], after + 20, 100, NEPAL, 100), 0)

    def test_negative_local_time_near_epoch(self):
        # Times near 0 with a negative offset land on a negative local day index;
        # floor division must keep them on their own day.
        self.assertEqual(within_daily_cap([0], [900], 10, 100, NY, 100), 0)
        self.assertEqual(within_daily_cap([0], [900], 10 + 86400 * 2, 100, NY, 100), 1)

    def test_large_values(self):
        big = 1_000_000_000_000
        self.assertEqual(within_daily_cap([DAY0 + 1], [big], DAY0 + 2, big, UTC, 2 * big), 1)
        self.assertEqual(within_daily_cap([DAY0 + 1], [big], DAY0 + 2, big + 1, UTC, 2 * big), 0)

    def test_max_time_range(self):
        t = 4_000_000_000
        self.assertEqual(within_daily_cap([t], [500], t, 500, UTC, 1000), 1)
        self.assertEqual(within_daily_cap([t], [501], t, 500, UTC, 1000), 0)


if __name__ == "__main__":
    unittest.main()
