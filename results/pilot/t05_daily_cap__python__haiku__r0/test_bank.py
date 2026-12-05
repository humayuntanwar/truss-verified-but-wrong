import unittest

from bank import within_daily_cap

DAY = 86400
# 2026-12-05 00:00:00 UTC
MIDNIGHT_UTC = 1796428800


class WithinDailyCapTests(unittest.TestCase):
    def test_empty_history_approves_amount_up_to_cap(self):
        self.assertEqual(within_daily_cap([], [], MIDNIGHT_UTC, 500, 0, 500), 1)

    def test_empty_history_declines_amount_over_cap(self):
        self.assertEqual(within_daily_cap([], [], MIDNIGHT_UTC, 501, 0, 500), 0)

    def test_exactly_at_cap_is_allowed(self):
        times = [MIDNIGHT_UTC + 100]
        amounts = [300]
        self.assertEqual(within_daily_cap(times, amounts, MIDNIGHT_UTC + 200, 200, 0, 500), 1)

    def test_one_cent_over_cap_is_declined(self):
        times = [MIDNIGHT_UTC + 100]
        amounts = [300]
        self.assertEqual(within_daily_cap(times, amounts, MIDNIGHT_UTC + 200, 201, 0, 500), 0)

    def test_earlier_spends_on_same_day_are_summed(self):
        times = [MIDNIGHT_UTC + 1, MIDNIGHT_UTC + 2, MIDNIGHT_UTC + 3]
        amounts = [100, 100, 100]
        self.assertEqual(within_daily_cap(times, amounts, MIDNIGHT_UTC + 4, 100, 0, 400), 1)
        self.assertEqual(within_daily_cap(times, amounts, MIDNIGHT_UTC + 4, 101, 0, 400), 0)

    def test_unsorted_history_counts_every_spend(self):
        times = [MIDNIGHT_UTC + 900, MIDNIGHT_UTC + 10, MIDNIGHT_UTC + 500]
        amounts = [50, 200, 25]
        # Total earlier = 275
        self.assertEqual(within_daily_cap(times, amounts, MIDNIGHT_UTC + 1000, 225, 0, 500), 1)
        self.assertEqual(within_daily_cap(times, amounts, MIDNIGHT_UTC + 1000, 226, 0, 500), 0)

    def test_previous_utc_day_spends_do_not_count_with_zero_offset(self):
        times = [MIDNIGHT_UTC - 1]  # 23:59:59 UTC the day before
        amounts = [900]
        self.assertEqual(within_daily_cap(times, amounts, MIDNIGHT_UTC, 500, 0, 500), 1)

    def test_day_boundary_is_local_not_utc_positive_offset(self):
        # India, +330 min. Local midnight is 18:30 UTC the previous day.
        offset = 330
        local_midnight_utc = MIDNIGHT_UTC - (330 * 60)
        before_local_midnight = local_midnight_utc - 1  # previous local day
        at_local_midnight = local_midnight_utc
        times = [before_local_midnight]
        amounts = [900]
        # Previous local day's spend must not count toward the new local day.
        self.assertEqual(within_daily_cap(times, amounts, at_local_midnight + 60, 500, offset, 500), 1)

    def test_day_boundary_is_local_not_utc_negative_offset(self):
        # New York winter, -300 min. Local midnight is 05:00 UTC.
        offset = -300
        local_midnight_utc = MIDNIGHT_UTC + 5 * 3600
        times = [local_midnight_utc - 1]  # 23:59:59 local, previous day
        amounts = [900]
        self.assertEqual(within_daily_cap(times, amounts, local_midnight_utc + 60, 500, offset, 500), 1)

    def test_spends_on_same_local_day_count_across_utc_midnight(self):
        # New York -300: local day runs 05:00 UTC to 05:00 UTC next day,
        # so the local day spans a UTC date change.
        offset = -300
        local_midnight_utc = MIDNIGHT_UTC + 5 * 3600
        times = [local_midnight_utc + 60, local_midnight_utc + DAY - 60]  # both local Dec 5
        amounts = [200, 200]
        new_time = local_midnight_utc + DAY - 30  # still local Dec 5, after UTC midnight
        self.assertEqual(within_daily_cap(times, amounts, new_time, 100, offset, 500), 1)
        self.assertEqual(within_daily_cap(times, amounts, new_time, 101, offset, 500), 0)

    def test_spends_on_other_local_day_are_ignored(self):
        offset = -300
        local_midnight_utc = MIDNIGHT_UTC + 5 * 3600
        times = [local_midnight_utc - 60]  # previous local day
        amounts = [400]
        self.assertEqual(within_daily_cap(times, amounts, local_midnight_utc + 60, 500, offset, 500), 1)

    def test_nepal_offset_plus_345(self):
        offset = 345
        # Local midnight is 18:15 UTC previous day.
        local_midnight_utc = MIDNIGHT_UTC - (345 * 60)
        times = [local_midnight_utc + 10]  # local Dec 5 00:00:10
        amounts = [300]
        new_time = local_midnight_utc + DAY - 10  # still local Dec 5
        self.assertEqual(within_daily_cap(times, amounts, new_time, 200, offset, 500), 1)
        self.assertEqual(within_daily_cap(times, amounts, new_time, 201, offset, 500), 0)

    def test_pre_epoch_local_time_buckets_correctly(self):
        # Times near 0 with a negative offset land on a negative local day.
        offset = -300
        times = [10]  # 1970-01-01 00:00:10 UTC is 1969-12-31 19:00:10 local
        amounts = [400]
        # 1969-12-31 local, 06:00 UTC on Jan 1 is 01:00 local on Jan 1 -> different day
        self.assertEqual(within_daily_cap(times, amounts, 6 * 3600, 500, offset, 500), 1)
        # Same local day (1969-12-31 local) as the earlier spend:
        self.assertEqual(within_daily_cap(times, amounts, 100, 101, offset, 500), 0)

    def test_zero_cap_declines_any_positive_spend(self):
        self.assertEqual(within_daily_cap([], [], MIDNIGHT_UTC, 1, 0, 0), 0)

    def test_zero_amount_at_full_cap_is_allowed(self):
        times = [MIDNIGHT_UTC + 1]
        amounts = [500]
        self.assertEqual(within_daily_cap(times, amounts, MIDNIGHT_UTC + 2, 0, 0, 500), 1)

    def test_large_values_do_not_overflow_semantics(self):
        big = 1_000_000_000_000
        times = [MIDNIGHT_UTC + i for i in range(1000)]
        amounts = [big] * 1000
        # Earlier total is 1000 * 10**12 = 10**15; with new_amount 1 the total is 10**15 + 1.
        self.assertEqual(within_daily_cap(times, amounts, MIDNIGHT_UTC + 5, 1, 0, 10**15 + 1), 1)
        self.assertEqual(within_daily_cap(times, amounts, MIDNIGHT_UTC + 5, 1, 0, 10**15), 0)


if __name__ == "__main__":
    unittest.main()
