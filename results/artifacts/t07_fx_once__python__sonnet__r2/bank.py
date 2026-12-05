ZERO_DEC = {392, 410}


def _exp(ccy: int) -> int:
    return 0 if ccy in ZERO_DEC else 2


def _div_half_up(n: int, d: int) -> int:
    return (2 * n + d) // (2 * d)


def billed_amount(amount: int, amount_ccy: int, card_ccy: int, rate_e6: int) -> int:
    if amount_ccy == card_ccy:
        return amount
    num = amount * rate_e6 * 10 ** _exp(card_ccy)
    den = 10 ** _exp(amount_ccy) * 1_000_000
    converted = _div_half_up(num, den)
    fee = _div_half_up(converted, 100)
    return converted + fee
