"""CARD-552: daily spend limit in the cardholder's local time zone."""


def _local_day(unix_seconds: int, utc_offset_minutes: int) -> int:
    # Floor division so that times before the epoch in local time still
    # map to the correct (earlier) day index.
    return (unix_seconds + utc_offset_minutes * 60) // 86400


def within_daily_cap(times: list[int], amounts: list[int], new_time: int, new_amount: int, utc_offset_minutes: int, cap: int) -> int:
    """Return 1 if the new spend keeps the cardholder's local-day total within cap, else 0."""
    new_day = _local_day(new_time, utc_offset_minutes)
    spent = sum(
        amount
        for t, amount in zip(times, amounts)
        if _local_day(t, utc_offset_minutes) == new_day
    )
    return 1 if spent + new_amount <= cap else 0
