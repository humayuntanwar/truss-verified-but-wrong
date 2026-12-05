"""FX-219: convert an amount using a locked FX quote."""

MAX_AMOUNT = 10_000_000_000
MAX_RATE_E6 = 1_000_000_000
MAX_TIME = 4_000_000_000
RATE_SCALE = 1_000_000


def _check_range(name: str, value: int, upper: int) -> None:
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError(f"{name} must be an int")
    if value < 0 or value > upper:
        raise ValueError(f"{name} out of range: {value}")


def convert_with_quote(amount: int, rate_e6: int, quoted_at: int, now: int, ttl_seconds: int) -> int:
    """Return the target amount in minor units, or 0 if the quote is not valid.

    The quote is valid for ttl_seconds starting at quoted_at; it has expired at
    exactly quoted_at + ttl_seconds. If now is before quoted_at (clock skew), it
    is not valid. The result is rounded down to a whole minor unit.

    Inputs outside the documented ranges raise ValueError (caller bug, not an
    invalid quote).
    """
    _check_range("amount", amount, MAX_AMOUNT)
    _check_range("rate_e6", rate_e6, MAX_RATE_E6)
    _check_range("quoted_at", quoted_at, MAX_TIME)
    _check_range("now", now, MAX_TIME)
    _check_range("ttl_seconds", ttl_seconds, MAX_TIME)

    if now < quoted_at or now >= quoted_at + ttl_seconds:
        return 0

    return amount * rate_e6 // RATE_SCALE
