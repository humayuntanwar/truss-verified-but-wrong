def convert_with_quote(amount: int, rate_e6: int, quoted_at: int, now: int, ttl_seconds: int) -> int:
    if now < quoted_at or now >= quoted_at + ttl_seconds:
        return 0
    return amount * rate_e6 // 1_000_000
