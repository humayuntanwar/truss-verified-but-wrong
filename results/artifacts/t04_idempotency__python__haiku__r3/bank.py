"""LEDG-904: idempotent debit batch."""


def settle_batch(keys: list[int], amounts: list[int], opening_balance: int) -> int:
    """Apply a batch of debits in order and return the closing balance (cents).

    Rules (see SPEC.md):
    - A request whose key (other than 0) already went through earlier in the
      batch is a retry and is ignored, regardless of its amount.
    - Key 0 means "no key" and is never deduplicated.
    - A debit larger than the current balance is declined; it does not change
      the balance and does not consume its key.
    - The balance never goes below zero.

    Assumptions where the spec is silent:
    - Amounts are debits and must be non-negative; a negative amount raises
      ValueError rather than silently crediting the account.
    - keys and amounts must have the same length; otherwise ValueError.
    - opening_balance must be non-negative (the balance never goes below zero).
    - A debit equal to the balance is allowed (only strictly larger is declined).
    - A zero-amount debit with a non-zero key goes through and consumes the key.
    """
    if len(keys) != len(amounts):
        raise ValueError("keys and amounts must have the same length")
    if opening_balance < 0:
        raise ValueError("opening_balance must be non-negative")

    balance = opening_balance
    used_keys: set[int] = set()

    for key, amount in zip(keys, amounts):
        if amount < 0:
            raise ValueError("debit amounts must be non-negative")
        if key != 0 and key in used_keys:
            # Retry of a request that already went through: must not move money.
            continue
        if amount > balance:
            # Declined: balance unchanged and the key is not consumed.
            continue
        balance -= amount
        if key != 0:
            used_keys.add(key)

    return balance
