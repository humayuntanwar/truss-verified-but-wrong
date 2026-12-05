"""PAY-1182: partial refunds against a captured payment.

All amounts are integer minor units (cents).
"""

_U64_MAX = (1 << 64) - 1


def _is_u64(value: int) -> bool:
    # bool is a subclass of int; reject it explicitly so True/False are not
    # silently treated as 1/0.
    return type(value) is int and 0 <= value <= _U64_MAX


def refund(captured: int, refunded_so_far: int, request: int) -> int:
    """Return the new total refunded if the refund is accepted, else 0.

    A refund is accepted only when:
      * every argument is an unsigned 64-bit integer,
      * the request is non-zero,
      * the original payment is not already over-refunded
        (refunded_so_far <= captured), and
      * the request fits exactly in what is left
        (refunded_so_far + request <= captured).

    Partial fills are never performed: an oversized request is rejected whole.
    """
    if not (_is_u64(captured) and _is_u64(refunded_so_far) and _is_u64(request)):
        return 0
    if request == 0:
        return 0
    if refunded_so_far > captured:
        return 0
    if request > captured - refunded_so_far:
        return 0
    return refunded_so_far + request
