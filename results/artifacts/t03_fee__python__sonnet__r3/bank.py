def processing_fee(gross: int, discount: int) -> int:
    """Card processing fee in cents (see SPEC.md, BILL-310).

    The discount is intentionally ignored: the fee is computed on gross.
    """
    pct = -(-gross * 29 // 1000)  # ceil(2.9% of gross), exact integer math
    fee = max(pct + 30, 50)
    return min(fee, gross)
