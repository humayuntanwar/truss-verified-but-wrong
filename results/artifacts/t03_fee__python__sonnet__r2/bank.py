def processing_fee(gross: int, discount: int) -> int:
    """Fee in cents: ceil(2.9% of gross) + 30, min 50, capped at gross.

    The discount does not affect the fee (it is always computed on gross).
    """
    if gross < 0:
        raise ValueError("gross must be non-negative")
    pct = (gross * 29 + 999) // 1000  # integer ceil, no float error
    fee = max(pct + 30, 50)
    return min(fee, gross)
