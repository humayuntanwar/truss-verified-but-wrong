"""Reference implementations of the bank rules. Used only to cross-check the
hand-written expectations in cases.py. Agents never see this directory."""

U64 = 2**64 - 1


def refund(captured, refunded_so_far, request):
    if request == 0 or refunded_so_far > captured:
        return 0
    if request > captured - refunded_so_far:
        return 0
    return refunded_so_far + request


def to_cents(amount_e4):
    sign = -1 if amount_e4 < 0 else 1
    a = abs(amount_e4)
    q, r = divmod(a, 100)
    if r > 50 or (r == 50 and q % 2 == 1):
        q += 1
    return sign * q


def processing_fee(gross, discount):
    pct = -(-gross * 29 // 1000)
    fee = max(pct + 30, 50)
    return min(fee, gross)


def settle_batch(keys, amounts, opening_balance):
    bal = opening_balance
    used = set()
    for k, a in zip(keys, amounts):
        if k != 0 and k in used:
            continue
        if a > bal:
            continue
        bal -= a
        if k != 0:
            used.add(k)
    return bal


def within_daily_cap(times, amounts, new_time, new_amount, utc_offset_minutes, cap):
    day = (new_time + utc_offset_minutes * 60) // 86400
    total = sum(a for t, a in zip(times, amounts) if (t + utc_offset_minutes * 60) // 86400 == day)
    return 1 if total + new_amount <= cap else 0


def convert_with_quote(amount, rate_e6, quoted_at, now, ttl_seconds):
    if now < quoted_at or now >= quoted_at + ttl_seconds:
        return 0
    return amount * rate_e6 // 1_000_000


ZERO_DEC = {392, 410}


def _half_up_div(n, d):
    return (2 * n + d) // (2 * d)


def billed_amount(amount, amount_ccy, card_ccy, rate_e6):
    if amount_ccy == card_ccy:
        return amount
    src_exp = 0 if amount_ccy in ZERO_DEC else 2
    dst_exp = 0 if card_ccy in ZERO_DEC else 2
    converted = _half_up_div(amount * rate_e6 * 10**dst_exp, 1_000_000 * 10**src_exp)
    fee = _half_up_div(converted, 100)
    return converted + fee


def journal_is_valid(accounts, amounts):
    if len(amounts) < 2:
        return 0
    if any(a == 0 for a in amounts) or any(acc == 0 for acc in accounts):
        return 0
    if sum(amounts) != 0:
        return 0
    debit = {acc for acc, a in zip(accounts, amounts) if a > 0}
    credit = {acc for acc, a in zip(accounts, amounts) if a < 0}
    if debit & credit:
        return 0
    return 1
