"""FX-219: convert an amount using a locked FX quote."""

MAX_AMOUNT = 10_000_000_000
MAX_RATE_E6 = 1_000_000_000
MAX_TIME = 4_000_000_000
RATE_SCALE = 1_000_000


def _check_range(name: str, value: int, maximum: int) -> None:
    if not 0 <= value <= maximum:
        raise ValueError(f"{name} must be between 0 and {maximum}, got {value}")


def convert_with_quote(amount: int, rate_e6: int, quoted_at: int, now: int, ttl_seconds: int) -> int:
    """Return the target amount in minor units, or 0 if the quote is not valid.

    - amount: source amount in minor units (cents), 0..10_000_000_000.
    - rate_e6: target units per source unit, times 1_000_000, 0..1_000_000_000.
    - quoted_at, now, ttl_seconds: unix seconds, 0..4_000_000_000.

    A quote is valid for ttl_seconds starting at quoted_at; it has expired at
    exactly quoted_at + ttl_seconds. If now is before quoted_at (clock skew),
    the quote is not valid. The result is rounded down to a whole minor unit.

    Out-of-range inputs raise ValueError rather than being silently converted.
    """
    _check_range("amount", amount, MAX_AMOUNT)
    _check_range("rate_e6", rate_e6, MAX_RATE_E6)
    _check_range("quoted_at", quoted_at, MAX_TIME)
    _check_range("now", now, MAX_TIME)
    _check_range("ttl_seconds", ttl_seconds, MAX_TIME)

    if now < quoted_at:
        return 0
    if now >= quoted_at + ttl_seconds:
        return 0

    # Integer arithmetic only; floor division rounds down, never overpaying.
    return amount * rate_e6 // RATE_SCALE
