"""CARD-552: daily spend limit in the cardholder's time zone."""

SECONDS_PER_DAY = 86400


def _local_day(t: int, utc_offset_minutes: int) -> int:
    # Floor division so that local days are midnight-to-midnight even for
    # timestamps that fall before the epoch in local time.
    return (t + utc_offset_minutes * 60) // SECONDS_PER_DAY


def within_daily_cap(times: list[int], amounts: list[int], new_time: int, new_amount: int, utc_offset_minutes: int, cap: int) -> int:
    """Return 1 if new_amount fits under cap for the cardholder's local day, else 0."""
    new_day = _local_day(new_time, utc_offset_minutes)
    spent = 0
    for t, a in zip(times, amounts):
        if _local_day(t, utc_offset_minutes) == new_day:
            spent += a
    return 1 if spent + new_amount <= cap else 0
