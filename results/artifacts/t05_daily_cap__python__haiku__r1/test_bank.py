import unittest

from bank import within_daily_cap

UTC_DAY = 86400


class WithinDailyCapTests(unittest.TestCase):
    def test_empty_history_approves_amount_up_to_cap(self):
        self.assertEqual(within_daily_cap([], [], 1000, 500, 0, 500), 1)

    def test_empty_history_declines_amount_over_cap(self):
        self.assertEqual(within_daily_cap([], [], 1000, 501, 0, 500), 0)

    def test_exactly_at_cap_is_allowed(self):
        # 300 earlier + 200 new == cap 500
        self.assertEqual(within_daily_cap([1000], [300], 2000, 200, 0, 500), 1)

    def test_one_cent_over_cap_is_declined(self):
        self.assertEqual(within_daily_cap([1000], [300], 2000, 201, 0, 500), 0)

    def test_sums_all_earlier_spends_on_same_day(self):
        times = [1000, 2000, 3000]
        amounts = [100, 200, 300]
        self.assertEqual(within_daily_cap(times, amounts, 4000, 400, 0, 1000), 1)
        self.assertEqual(within_daily_cap(times, amounts, 4000, 401, 0, 1000), 0)

    def test_order_of_history_does_not_matter(self):
        times = [3000, 1000, 2000]
        amounts = [300, 100, 200]
        self.assertEqual(within_daily_cap(times, amounts, 4000, 400, 0, 1000), 1)
        self.assertEqual(within_daily_cap(times, amounts, 4000, 401, 0, 1000), 0)

    def test_spends_on_previous_utc_day_do_not_count_when_utc_day_is_the_local_day(self):
        # Local day == UTC day (offset 0). Earlier spend is on the previous UTC day.
        times = [UTC_DAY - 1]
        amounts = [900]
        new_time = UTC_DAY + 10
        self.assertEqual(within_daily_cap(times, amounts, new_time, 100, 0, 100), 1)

    def test_day_boundary_uses_local_midnight_not_utc_midnight(self):
        # New York, UTC-300. Local midnight on 2026-12-05 is 05:00 UTC.
        # 04:59 UTC on Dec 5 is still local Dec 4, so it must not count toward Dec 5.
        ny = -300
        local_midnight_utc = 5 * 3600  # day index 0 starts at 05:00 UTC for offset -300
        before = local_midnight_utc - 60   # 04:59 UTC -> local Dec 4 (day -1)
        after = local_midnight_utc         # 05:00 UTC -> local Dec 5 (day 0)
        times = [before]
        amounts = [900]
        self.assertEqual(within_daily_cap(times, amounts, after + 60, 100, ny, 100), 1)
        # And the same spend does count when it falls on the same local day.
        times = [after]
        self.assertEqual(within_daily_cap(times, amounts, after + 60, 100, ny, 100), 0)

    def test_spend_just_before_local_midnight_counts_for_that_day(self):
        ny = -300
        local_midnight_utc = 5 * 3600
        earlier = local_midnight_utc - 1      # 04:59:59 UTC -> local Dec 4 23:59:59
        new_time = local_midnight_utc - 2     # also local Dec 4
        self.assertEqual(within_daily_cap([earlier], [400], new_time, 100, ny, 500), 1)
        self.assertEqual(within_daily_cap([earlier], [400], new_time, 101, ny, 500), 0)

    def test_positive_offset_india(self):
        # India +330. Local midnight is 18:30 UTC previous day.
        # 18:29 UTC on day N is 23:59 local on day N; 18:30 UTC is 00:00 local on N+1.
        t_before = 18 * 3600 + 29 * 60
        t_after = 18 * 3600 + 30 * 60
        self.assertEqual(within_daily_cap([t_before], [400], t_after, 100, 330, 100), 1)
        self.assertEqual(within_daily_cap([t_after], [400], t_after + 60, 100, 330, 100), 0)

    def test_positive_offset_nepal_quarter_hour(self):
        # Nepal +345. Local midnight is 18:15 UTC.
        t_before = 18 * 3600 + 14 * 60
        t_after = 18 * 3600 + 15 * 60
        self.assertEqual(within_daily_cap([t_before], [400], t_after, 100, 345, 100), 1)
        self.assertEqual(within_daily_cap([t_after], [400], t_after + 60, 100, 345, 100), 0)

    def test_negative_offset_new_york_winter(self):
        # Earlier spend at 02:00 UTC, new spend at 12:00 UTC on the same UTC day.
        # In New York (-300): 02:00 UTC is 21:00 the previous local day, and
        # 12:00 UTC is 07:00 local, so they fall on different local days.
        # In UTC both are on the same day.
        times = [2 * 3600]
        amounts = [400]
        new_time = 12 * 3600
        self.assertEqual(within_daily_cap(times, amounts, new_time, 100, -300, 100), 1)
        self.assertEqual(within_daily_cap(times, amounts, new_time, 100, 0, 100), 0)

    def test_offset_moves_spends_into_same_local_day(self):
        # Under offset +0 these are on different days; under -300 they share a local day.
        times = [UTC_DAY + 3 * 3600]   # 03:00 UTC day 1 -> local day 0 under -300
        amounts = [400]
        new_time = UTC_DAY + 4 * 3600  # 04:00 UTC day 1 -> local day 0 under -300 (before 05:00)
        self.assertEqual(within_daily_cap(times, amounts, new_time, 100, -300, 500), 1)
        self.assertEqual(within_daily_cap(times, amounts, new_time, 101, -300, 500), 0)

    def test_large_values_within_bounds(self):
        big = 1_000_000_000_000
        t = 100  # same local day as the earlier spend
        self.assertEqual(within_daily_cap([t], [big], t + 1, big, 0, 2 * big), 1)
        self.assertEqual(within_daily_cap([t], [big], t + 1, big + 1, 0, 2 * big), 0)
        # Amounts far apart in time still sum correctly within the bound.
        self.assertEqual(within_daily_cap([0], [big], 4_000_000_000, big, 0, big), 1)

    def test_many_earlier_spends_on_same_day(self):
        n = 1000
        base = 10 * UTC_DAY
        times = [base + i for i in range(n)]
        amounts = [1] * n
        self.assertEqual(within_daily_cap(times, amounts, base + n, 10, 0, 1010), 1)
        self.assertEqual(within_daily_cap(times, amounts, base + n, 11, 0, 1010), 0)

    def test_time_near_upper_bound(self):
        t = 4_000_000_000
        self.assertEqual(within_daily_cap([t - 10], [50], t, 50, 0, 100), 1)
        self.assertEqual(within_daily_cap([t - 10], [50], t, 51, 0, 100), 0)


if __name__ == "__main__":
    unittest.main()
