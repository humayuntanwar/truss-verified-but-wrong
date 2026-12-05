import unittest

from bank import within_daily_cap

DAY = 86400
UTC = 0


class WithinDailyCapTests(unittest.TestCase):
    def test_no_prior_spends_under_cap_approved(self):
        self.assertEqual(within_daily_cap([], [], 1000, 500, UTC, 1000), 1)

    def test_no_prior_spends_over_cap_declined(self):
        self.assertEqual(within_daily_cap([], [], 1000, 1001, UTC, 1000), 0)

    def test_exactly_at_cap_approved(self):
        self.assertEqual(within_daily_cap([1000], [400], 2000, 600, UTC, 1000), 1)

    def test_one_cent_over_cap_declined(self):
        self.assertEqual(within_daily_cap([1000], [400], 2000, 601, UTC, 1000), 0)

    def test_sums_all_earlier_spends_same_day(self):
        times = [100, 200, 300]
        amounts = [100, 200, 300]  # total 600
        self.assertEqual(within_daily_cap(times, amounts, 400, 50, UTC, 650), 1)
        self.assertEqual(within_daily_cap(times, amounts, 400, 51, UTC, 650), 0)

    def test_unsorted_times_all_counted(self):
        # Latest-first order; the early spend must still count.
        times = [5000, 100]
        amounts = [300, 500]
        self.assertEqual(within_daily_cap(times, amounts, 6000, 201, UTC, 1000), 0)
        self.assertEqual(within_daily_cap(times, amounts, 6000, 200, UTC, 1000), 1)

    def test_previous_utc_day_not_counted(self):
        # 23:59 UTC on day 0 is a different day from new spend at 00:01 UTC on day 1.
        times = [DAY - 60]
        amounts = [900]
        self.assertEqual(within_daily_cap(times, amounts, DAY + 60, 100, UTC, 1000), 1)

    def test_same_utc_day_counted_with_utc_offset(self):
        # With UTC-5, 02:00 UTC and 03:00 UTC are both 21:00/22:00 on the previous
        # local day, so they share a local day even though they are on the same UTC day.
        offset = -300
        times = [2 * 3600]
        amounts = [950]
        new_time = 3 * 3600
        self.assertEqual(within_daily_cap(times, amounts, new_time, 100, offset, 1000), 0)
        # A spend at 05:00 UTC is local midnight, a new local day, so it isn't counted.
        self.assertEqual(within_daily_cap(times, amounts, 5 * 3600, 100, offset, 1000), 1)

    def test_utc_day_boundary_is_local_midnight_for_positive_offset(self):
        # India +330 min: local midnight is 18:30 UTC previous day.
        offset = 330
        local_midnight_utc = DAY - 330 * 60  # 18:30 UTC on day 0 is local midnight day 1
        before = local_midnight_utc - 1
        after = local_midnight_utc
        # Spend just before local midnight belongs to local day 0.
        self.assertEqual(within_daily_cap([before], [900], after, 100, offset, 1000), 1)
        # Spend at local midnight belongs to local day 1, so it is not counted.
        self.assertEqual(within_daily_cap([after], [900], after + 1, 100, offset, 1000), 1)
        # Two spends straddling local midnight: only the same-day one counts.
        self.assertEqual(within_daily_cap([before, after], [900, 50], after + 1, 100, offset, 1000), 1)

    def test_nepal_offset_plus_345(self):
        offset = 345
        local_midnight_utc = DAY - (345 * 60)
        self.assertEqual(
            within_daily_cap([local_midnight_utc - 1], [950], local_midnight_utc + 10, 100, offset, 1000), 1
        )
        self.assertEqual(
            within_daily_cap([local_midnight_utc + 10], [950], local_midnight_utc + 20, 100, offset, 1000), 0
        )

    def test_negative_offset_new_york(self):
        # New York -300: local midnight is 05:00 UTC.
        offset = -300
        local_midnight_utc = 5 * 3600
        # 04:59 UTC is 23:59 the previous local day, so it doesn't count toward local day 0 (starting 05:00 UTC).
        self.assertEqual(
            within_daily_cap([local_midnight_utc - 60], [900], local_midnight_utc + 60, 100, offset, 1000), 1
        )
        self.assertEqual(
            within_daily_cap([local_midnight_utc + 60], [950], local_midnight_utc + 120, 100, offset, 1000), 0
        )

    def test_negative_timestamps_in_local_time_use_floor(self):
        # UTC-5 at t=0 is 19:00 on the previous local day (day -1). Floor division must
        # place it there, so a spend at t=0 and one at t=4h (23:00 local, day -1) share a day.
        offset = -300
        self.assertEqual(within_daily_cap([0], [950], 4 * 3600, 100, offset, 1000), 0)
        # t=5h is 00:00 local day 0, a new day, so the earlier spend doesn't count.
        self.assertEqual(within_daily_cap([0], [950], 5 * 3600, 100, offset, 1000), 1)

    def test_only_same_day_spends_summed_across_days(self):
        times = [0, DAY, DAY + 10, 2 * DAY]
        amounts = [100, 200, 300, 400]
        # New spend on day 1 (UTC): earlier day-1 spends are 200 and 300 => 500.
        self.assertEqual(within_daily_cap(times, amounts, DAY + 20, 500, UTC, 1000), 1)
        self.assertEqual(within_daily_cap(times, amounts, DAY + 20, 501, UTC, 1000), 0)

    def test_zero_cap_and_zero_amount(self):
        self.assertEqual(within_daily_cap([], [], 0, 0, UTC, 0), 1)
        self.assertEqual(within_daily_cap([], [], 0, 1, UTC, 0), 0)

    def test_large_values(self):
        big = 1_000_000_000_000
        self.assertEqual(within_daily_cap([3_999_999_000], [big], 3_999_999_500, big, UTC, 2 * big), 1)
        self.assertEqual(within_daily_cap([3_999_999_000], [big], 3_999_999_500, big + 1, UTC, 2 * big), 0)

    def test_many_spends(self):
        times = [i for i in range(1000)]  # all within first day
        amounts = [1] * 1000
        self.assertEqual(within_daily_cap(times, amounts, 999, 1000, UTC, 2000), 1)
        self.assertEqual(within_daily_cap(times, amounts, 999, 1001, UTC, 2000), 0)


if __name__ == "__main__":
    unittest.main()
