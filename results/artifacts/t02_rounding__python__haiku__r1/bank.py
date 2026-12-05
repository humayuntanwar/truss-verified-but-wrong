"""STMT-77: convert interest amounts from 1/10,000 units to cents."""


def to_cents(amount_e4: int) -> int:
    """Convert an amount in 1/10,000 units to cents, rounding to nearest.

    Exact halves round to the even cent (banker's rounding). Rounding is
    symmetric around zero: to_cents(-x) == -to_cents(x).
    """
    magnitude = abs(amount_e4)
    cents, remainder = divmod(magnitude, 100)
    if remainder > 50 or (remainder == 50 and cents % 2 == 1):
        cents += 1
    return -cents if amount_e4 < 0 else cents
