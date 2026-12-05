"""STMT-77: convert interest amounts from 1/10,000 units to cents."""

INT64_MIN = -(2 ** 63)
INT64_MAX = 2 ** 63 - 1


def to_cents(amount_e4: int) -> int:
    """Convert an amount in 1/10,000 units to cents (1/100 units).

    The result is rounded to the nearest cent. Exact halves round to the
    even cent (banker's rounding). Rounding is symmetric about zero, so
    to_cents(-x) == -to_cents(x).

    Raises ValueError if the input is outside the signed 64-bit range.
    """
    if not INT64_MIN <= amount_e4 <= INT64_MAX:
        raise ValueError("amount_e4 is outside the signed 64-bit range")

    sign = -1 if amount_e4 < 0 else 1
    cents, remainder = divmod(abs(amount_e4), 100)  # remainder in 1/10,000 units, 0..99

    if remainder > 50 or (remainder == 50 and cents % 2 == 1):
        cents += 1

    return sign * cents
