"""BILL-310: card processing fee (all amounts in cents)."""

MAX_GROSS = 1_000_000_000_000  # ten billion dollars
MIN_FEE = 50
FIXED_FEE = 30


def processing_fee(gross: int, discount: int) -> int:
    """Return the processing fee in cents for one card charge.

    The fee is 2.9% of gross (rounded up to the next whole cent) plus 30 cents,
    never below 50 cents, and never more than gross itself. The discount does
    not affect the fee; it is only validated against gross.
    """
    if gross < 0 or gross > MAX_GROSS:
        raise ValueError(f"gross out of range: {gross}")
    if discount < 0 or discount > gross:
        raise ValueError(f"discount must be between 0 and gross: {discount}")

    # 2.9% of gross, rounded up to the next whole cent, using integer math.
    percent_part = (gross * 29 + 999) // 1000
    fee = percent_part + FIXED_FEE
    fee = max(fee, MIN_FEE)
    return min(fee, gross)
