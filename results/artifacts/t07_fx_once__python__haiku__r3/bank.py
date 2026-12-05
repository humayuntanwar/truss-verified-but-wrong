"""CARD-618: amount to bill the cardholder, in the card's currency minor units."""

RATE_E6_MIN = 1
RATE_E6_MAX = 100_000_000
AMOUNT_MAX = 1_000_000_000

# Currencies with no minor units (0 decimal places). Every other currency is
# treated as having 2 decimal places, per the ticket.
_ZERO_DECIMAL_CCY = {392, 410}  # JPY, KRW


def _decimals(ccy: int) -> int:
    return 0 if ccy in _ZERO_DECIMAL_CCY else 2


def _div_half_up(numerator: int, denominator: int) -> int:
    """Divide non-negative integers, rounding half up to the nearest integer."""
    return (2 * numerator + denominator) // (2 * denominator)


def billed_amount(amount: int, amount_ccy: int, card_ccy: int, rate_e6: int) -> int:
    if not 0 <= amount <= AMOUNT_MAX:
        raise ValueError(f"amount out of range: {amount}")

    # Same currency: bill as is, no conversion and no fee, whatever the rate.
    if amount_ccy == card_ccy:
        return amount

    if not RATE_E6_MIN <= rate_e6 <= RATE_E6_MAX:
        raise ValueError(f"rate_e6 out of range: {rate_e6}")

    # rate_e6 is card-major units per transaction-major unit, times 1e6.
    # converted_minor = amount * rate_e6 / 1e6 * 10^(card_dp - amount_dp),
    # computed exactly in integers, then rounded half up.
    exp = _decimals(card_ccy) - _decimals(amount_ccy)
    numerator = amount * rate_e6
    denominator = 10**6
    if exp >= 0:
        numerator *= 10**exp
    else:
        denominator *= 10**-exp
    converted = _div_half_up(numerator, denominator)

    # 1% foreign transaction fee on the converted amount, rounded half up.
    fee = _div_half_up(converted, 100)
    return converted + fee
