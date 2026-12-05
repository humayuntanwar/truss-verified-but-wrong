"""FX-219: convert using a locked FX quote."""

MAX_AMOUNT = 10_000_000_000
MAX_RATE_E6 = 1_000_000_000
MAX_TIME = 4_000_000_000
RATE_SCALE = 1_000_000


def _check_range(name: str, value: int, maximum: int) -> None:
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError(f"{name} must be an int")
    if value < 0 or value > maximum:
        raise ValueError(f"{name} out of range: {value}")


def convert_with_quote(amount: int, rate_e6: int, quoted_at: int, now: int, ttl_seconds: int) -> int:
    """Convert ``amount`` minor units using a locked quote.

    Returns the target amount in minor units, rounded down, or 0 if the quote
    is not valid at ``now``. A quote is valid for ``ttl_seconds`` starting at
    ``quoted_at``; at exactly ``quoted_at + ttl_seconds`` it has expired. A
    ``now`` earlier than ``quoted_at`` (clock skew) is invalid.

    Inputs outside the documented ranges raise ValueError rather than being
    silently treated as an invalid quote.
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

    # Both currencies have 2 decimals, so minor units scale directly by the rate.
    # Integer floor division rounds down, never paying out more than the rate implies.
    return amount * rate_e6 // RATE_SCALE
