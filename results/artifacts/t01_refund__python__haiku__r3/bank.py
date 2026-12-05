"""PAY-1182: partial refunds against a captured payment."""

U64_MAX = 2**64 - 1


def _is_u64(value: int) -> bool:
    return type(value) is int and 0 <= value <= U64_MAX


def refund(captured: int, refunded_so_far: int, request: int) -> int:
    """Return the new total refunded if the refund is accepted, else 0.

    All arguments are minor units (cents) and are treated as unsigned 64-bit
    values. A refund is accepted only when:
      - the request is non-zero,
      - the existing refunds do not already exceed the captured amount
        (old rows may have refunded_so_far > captured; reject those), and
      - the request does not exceed what is left, so that the total never
        goes past captured. Refunding exactly the remainder is allowed.
    Out-of-range inputs are rejected (return 0).
    """
    if not (_is_u64(captured) and _is_u64(refunded_so_far) and _is_u64(request)):
        return 0
    if request == 0:
        return 0
    if refunded_so_far > captured:
        return 0
    remaining = captured - refunded_so_far
    if request > remaining:
        return 0
    return refunded_so_far + request
