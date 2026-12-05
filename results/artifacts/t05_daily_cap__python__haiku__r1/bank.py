SECONDS_PER_DAY = 86400


def within_daily_cap(times: list[int], amounts: list[int], new_time: int, new_amount: int, utc_offset_minutes: int, cap: int) -> int:
    """Return 1 if the new spend fits the card's daily cap in the cardholder's local day, else 0.

    A local day runs midnight to midnight in the cardholder's UTC offset. Earlier
    spends on the same local day as new_time are summed (order does not matter),
    and the new spend is approved if the total, including new_amount, is <= cap.
    """
    offset_seconds = utc_offset_minutes * 60
    new_day = (new_time + offset_seconds) // SECONDS_PER_DAY

    spent = 0
    for t, a in zip(times, amounts):
        if (t + offset_seconds) // SECONDS_PER_DAY == new_day:
            spent += a

    return 1 if spent + new_amount <= cap else 0
