def journal_is_valid(accounts: list[int], amounts: list[int]) -> int:
    if len(accounts) != len(amounts) or len(accounts) < 2:
        return 0
    debit, credit = set(), set()
    total = 0  # Python ints are arbitrary precision: no wraparound
    for acct, amt in zip(accounts, amounts):
        if amt == 0 or acct == 0:
            return 0
        (debit if amt > 0 else credit).add(acct)
        total += amt
    if total != 0 or debit & credit:
        return 0
    return 1
