U64_MAX = 2**64 - 1


def refund(captured: int, refunded_so_far: int, request: int) -> int:
    """Return new total refunded if accepted, else 0."""
    for v in (captured, refunded_so_far, request):
        if not isinstance(v, int) or isinstance(v, bool) or not 0 <= v <= U64_MAX:
            return 0
    if request == 0 or refunded_so_far > captured:
        return 0
    # Compare against the remainder (never overflows, never negative here).
    if request > captured - refunded_so_far:
        return 0
    return refunded_so_far + request
