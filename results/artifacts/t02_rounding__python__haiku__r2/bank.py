INT64_MIN = -(1 << 63)
INT64_MAX = (1 << 63) - 1


def to_cents(amount_e4: int) -> int:
    """Convert an amount in 1/10,000 units to cents (1/100 units).

    Rounds to the nearest cent, with exact halves going to the even cent
    (banker's rounding). Rounding is symmetric about zero, so
    to_cents(-x) == -to_cents(x). Input and output are signed 64-bit values.
    """
    if not (INT64_MIN <= amount_e4 <= INT64_MAX):
        raise ValueError("amount_e4 is outside the signed 64-bit range")

    magnitude = -amount_e4 if amount_e4 < 0 else amount_e4
    cents, remainder = divmod(magnitude, 100)  # remainder is in 1/10,000 units, 0..99
    # Compare the remainder with half a cent (50). Ties go to the even cent.
    if remainder > 50 or (remainder == 50 and cents % 2 == 1):
        cents += 1

    return -cents if amount_e4 < 0 else cents
