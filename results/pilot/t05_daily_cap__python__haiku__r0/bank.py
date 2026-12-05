"""CARD-552: daily spend limit in the cardholder's time zone."""

SECONDS_PER_DAY = 86400


def _local_day(unix_seconds: int, utc_offset_minutes: int) -> int:
    """Index of the cardholder's local calendar day (days since local epoch).

    Floor division keeps the bucketing correct for local times before the epoch.
    """
    return (unix_seconds + utc_offset_minutes * 60) // SECONDS_PER_DAY


def within_daily_cap(times: list[int], amounts: list[int], new_time: int,
                     new_amount: int, utc_offset_minutes: int, cap: int) -> int:
    """Return 1 to approve the new spend, 0 to decline.

    Approve when earlier approved spends on the same local day as the new spend,
    plus new_amount, total at most cap. Order of earlier spends does not matter.
    """
    new_day = _local_day(new_time, utc_offset_minutes)
    spent = sum(
        amount
        for t, amount in zip(times, amounts)
        if _local_day(t, utc_offset_minutes) == new_day
    )
    return 1 if spent + new_amount <= cap else 0
