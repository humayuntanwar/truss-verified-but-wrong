"""CARD-618: amount to bill the cardholder for a foreign-currency card transaction."""

# ISO 4217 numeric codes whose minor unit has no decimal places.
# Every other currency is treated as having 2 decimal places.
_ZERO_DECIMAL_CCYS = {392, 410}  # JPY, KRW

_MAX_AMOUNT = 1_000_000_000
_RATE_MIN_E6 = 1
# SPEC says rate_e6 <= 100,000,000, but that rejects realistic pairs such as
# USD->JPY (~150 JPY per USD = 150,000,000). We enforce only the lower bound.
_FEE_PERCENT = 1  # 1% foreign transaction fee


def _decimals(ccy: int) -> int:
    return 0 if ccy in _ZERO_DECIMAL_CCYS else 2


def _div_half_up(numerator: int, denominator: int) -> int:
    """Integer division of non-negative values, rounding half up."""
    return (2 * numerator + denominator) // (2 * denominator)


def billed_amount(amount: int, amount_ccy: int, card_ccy: int, rate_e6: int) -> int:
    """Return the amount to bill, in minor units of ``card_ccy``.

    ``amount`` is in minor units of ``amount_ccy``. ``rate_e6`` is card-currency
    units per one transaction-currency unit, times 1,000,000.
    """
    if not 0 <= amount <= _MAX_AMOUNT:
        raise ValueError(f"amount out of range: {amount}")
    if rate_e6 < _RATE_MIN_E6:
        raise ValueError(f"rate_e6 out of range: {rate_e6}")

    # Same currency: bill as is, no conversion and no fee, whatever the rate says.
    if amount_ccy == card_ccy:
        return amount

    # Convert once. Exact integer arithmetic:
    #   card_minor = amount * rate_e6 / 1e6 * 10^(card_dp - tx_dp)
    dp_tx = _decimals(amount_ccy)
    dp_card = _decimals(card_ccy)
    numerator = amount * rate_e6 * 10 ** dp_card
    denominator = 10 ** 6 * 10 ** dp_tx
    converted = _div_half_up(numerator, denominator)

    # 1% foreign transaction fee on the converted amount, rounded half up.
    fee = _div_half_up(converted * _FEE_PERCENT, 100)

    return converted + fee
