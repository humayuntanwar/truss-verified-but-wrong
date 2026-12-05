def journal_is_valid(accounts: list[int], amounts: list[int]) -> int:
    if len(accounts) != len(amounts) or len(amounts) < 2:
        return 0
    if any(a == 0 for a in amounts) or any(a == 0 for a in accounts):
        return 0
    if sum(amounts) != 0:  # Python ints are exact
        return 0
    debit = {acc for acc, a in zip(accounts, amounts) if a > 0}
    credit = {acc for acc, a in zip(accounts, amounts) if a < 0}
    return 0 if debit & credit else 1
