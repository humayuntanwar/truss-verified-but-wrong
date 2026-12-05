def within_daily_cap(times: list[int], amounts: list[int], new_time: int, new_amount: int, utc_offset_minutes: int, cap: int) -> int:
    off = utc_offset_minutes * 60
    day = (new_time + off) // 86400
    total = new_amount
    for t, a in zip(times, amounts):
        if (t + off) // 86400 == day:
            total += a
    return 1 if total <= cap else 0
