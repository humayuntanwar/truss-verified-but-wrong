"""LEDG-120: validate a journal entry before posting."""

SUSPENSE_ACCOUNT = 0
MAX_LINES = 1000
INT64_MIN = -(2**63)
INT64_MAX = 2**63 - 1


def journal_is_valid(accounts: list[int], amounts: list[int]) -> int:
    """Return 1 if the entry can be posted, 0 otherwise.

    Line i posts amounts[i] (positive = debit, negative = credit) to accounts[i].
    """
    if len(accounts) != len(amounts):
        return 0
    if not 2 <= len(amounts) <= MAX_LINES:
        return 0

    total = 0
    debit_accounts = set()
    credit_accounts = set()
    for account, amount in zip(accounts, amounts):
        if not INT64_MIN <= amount <= INT64_MAX:
            return 0
        if amount == 0:
            return 0
        if account == SUSPENSE_ACCOUNT:
            return 0
        if amount > 0:
            debit_accounts.add(account)
        else:
            credit_accounts.add(account)
        total += amount

    if total != 0:
        return 0
    if debit_accounts & credit_accounts:
        return 0
    return 1
