"""BILL-310: card processing fee."""

MAX_GROSS = 1_000_000_000_000  # ten billion dollars, in cents
MIN_FEE = 50  # cents
PERCENT_NUMERATOR = 29  # 2.9% == 29 / 1000
PERCENT_DENOMINATOR = 1000
FLAT_FEE = 30  # cents


def processing_fee(gross: int, discount: int) -> int:
    """Return the processing fee in cents for one card charge.

    ``gross`` is the charge before any merchant discount; ``discount`` is the
    merchant discount on that charge. The fee is always computed on ``gross``;
    ``discount`` only has to be a valid amount (0 <= discount <= gross).

    Fee = ceil(2.9% of gross) + 30 cents, floored at 50 cents, and never more
    than ``gross`` itself.
    """
    if not 0 <= gross <= MAX_GROSS:
        raise ValueError(f"gross must be between 0 and {MAX_GROSS} cents")
    if not 0 <= discount <= gross:
        raise ValueError("discount must be between 0 and gross")

    # Round the percentage part up to the next whole cent using integer math.
    percent_part = -(-gross * PERCENT_NUMERATOR // PERCENT_DENOMINATOR)
    fee = percent_part + FLAT_FEE
    fee = max(fee, MIN_FEE)
    return min(fee, gross)
