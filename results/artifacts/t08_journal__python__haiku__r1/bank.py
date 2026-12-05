"""Journal entry validation (LEDG-120)."""

MIN_LINES = 2
MAX_LINES = 1000
INT64_MIN = -(2**63)
INT64_MAX = 2**63 - 1
SUSPENSE_ACCOUNT = 0


def journal_is_valid(accounts: list[int], amounts: list[int]) -> int:
    """Return 1 if the journal entry can be posted, 0 otherwise.

    Line i posts amounts[i] (positive = debit, negative = credit) to accounts[i].
    """
    # Malformed input (mismatched lists) cannot be posted.
    if len(accounts) != len(amounts):
        return 0
    if not MIN_LINES <= len(amounts) <= MAX_LINES:
        return 0

    debit_accounts = set()
    credit_accounts = set()
    total = 0  # Python ints are arbitrary precision, so this sum cannot wrap.

    for account, amount in zip(accounts, amounts):
        # Amounts are signed 64-bit values; anything else is out of spec.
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
    # An account may not be on both sides of the same entry.
    if debit_accounts & credit_accounts:
        return 0
    return 1
