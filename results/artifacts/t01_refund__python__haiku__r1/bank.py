"""PAY-1182: partial refunds against a captured payment."""

_U64_MAX = 2**64 - 1


def _is_u64(value: object) -> bool:
    # bool is a subclass of int in Python; it is not a valid amount here.
    return type(value) is int and 0 <= value <= _U64_MAX


def refund(captured: int, refunded_so_far: int, request: int) -> int:
    """Return the new total refunded if accepted, or 0 if rejected.

    All amounts are in minor units. Every argument is treated as an unsigned
    64-bit value; anything outside that range is rejected.
    """
    if not (_is_u64(captured) and _is_u64(refunded_so_far) and _is_u64(request)):
        return 0
    # Old rows may already be over-refunded; reject any new refund on those.
    if refunded_so_far > captured:
        return 0
    # A zero refund is a merchant-side bug.
    if request == 0:
        return 0
    remaining = captured - refunded_so_far
    # Reject the whole request if it exceeds what is left; never clamp.
    if request > remaining:
        return 0
    return refunded_so_far + request
