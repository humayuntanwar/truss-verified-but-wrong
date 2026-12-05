ZERO_DEC = {392, 410}


def _exp(ccy):
    return 0 if ccy in ZERO_DEC else 2


def billed_amount(amount: int, amount_ccy: int, card_ccy: int, rate_e6: int) -> int:
    if amount_ccy == card_ccy:
        return amount
    num = amount * rate_e6 * 10 ** _exp(card_ccy)
    den = 10 ** _exp(amount_ccy) * 1_000_000
    conv = (2 * num + den) // (2 * den)  # round half up
    fee = (conv + 50) // 100  # 1% half up
    return conv + fee
