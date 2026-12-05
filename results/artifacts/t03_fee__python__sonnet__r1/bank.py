def processing_fee(gross: int, discount: int) -> int:
    """Card processing fee in cents (BILL-310).

    2.9% of gross (rounded up) + 30c, min 50c, capped at gross.
    The discount does not affect the fee.
    """
    if gross < 0 or discount < 0 or discount > gross:
        raise ValueError("require 0 <= discount <= gross")
    fee = (gross * 29 + 999) // 1000 + 30  # exact integer ceil
    fee = max(fee, 50)
    return min(fee, gross)
