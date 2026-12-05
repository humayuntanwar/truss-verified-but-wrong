"""CARD-618: amount to bill the cardholder, in the card's currency minor units."""

# ISO 4217 numeric codes whose minor unit has no decimal places.
_ZERO_DECIMAL_CCYS = frozenset({392, 410})  # JPY, KRW

_MAX_AMOUNT = 1_000_000_000
_MIN_RATE_E6 = 1
_MAX_RATE_E6 = 100_000_000
_RATE_SCALE = 1_000_000
_FEE_PERCENT = 1  # 1 %


def _exponent(ccy: int) -> int:
    """Number of decimal places (minor-unit exponent) for an ISO 4217 numeric code."""
    return 0 if ccy in _ZERO_DECIMAL_CCYS else 2


def _div_half_up(num: int, den: int) -> int:
    """Integer num/den rounded half up. Both operands must be non-negative, den > 0."""
    return (2 * num + den) // (2 * den)


def billed_amount(amount: int, amount_ccy: int, card_ccy: int, rate_e6: int) -> int:
    """Return the amount to bill the cardholder, in minor units of card_ccy.

    - Same currency: the amount is billed as is (no conversion, no fee), whatever
      rate_e6 says.
    - Otherwise: convert once with rate_e6 (rounded half up to a whole card minor
      unit), then add a 1 % foreign transaction fee on the converted amount
      (rounded half up to a whole card minor unit).
    """
    if not 0 <= amount <= _MAX_AMOUNT:
        raise ValueError(f"amount out of range: {amount}")

    if amount_ccy == card_ccy:
        return amount

    if not _MIN_RATE_E6 <= rate_e6 <= _MAX_RATE_E6:
        raise ValueError(f"rate_e6 out of range: {rate_e6}")

    # converted (card minor) = amount (txn minor) * rate_e6 / 1e6 * 10^(card_exp - txn_exp)
    shift = _exponent(card_ccy) - _exponent(amount_ccy)
    num = amount * rate_e6
    den = _RATE_SCALE
    if shift >= 0:
        num *= 10 ** shift
    else:
        den *= 10 ** -shift
    converted = _div_half_up(num, den)

    # fee = converted * 1 / 100, rounded half up
    fee = _div_half_up(converted * _FEE_PERCENT, 100)
    return converted + fee
