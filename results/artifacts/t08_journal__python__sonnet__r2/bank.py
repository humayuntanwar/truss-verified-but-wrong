INT64_MIN = -(2**63)
INT64_MAX = 2**63 - 1
MAX_LINES = 1000


def journal_is_valid(accounts: list[int], amounts: list[int]) -> int:
    n = len(amounts)
    if len(accounts) != n or n < 2 or n > MAX_LINES:
        return 0
    debit, credit = set(), set()
    for acc, amt in zip(accounts, amounts):
        if amt == 0 or not INT64_MIN <= amt <= INT64_MAX:
            return 0
        if acc == 0:
            return 0
        (debit if amt > 0 else credit).add(acc)
    if debit & credit:
        return 0
    return 1 if sum(amounts) == 0 else 0  # Python ints never wrap
