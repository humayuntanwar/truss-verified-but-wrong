"""LEDG-904: idempotent debit batch."""


def settle_batch(keys: list[int], amounts: list[int], opening_balance: int) -> int:
    """Apply a batch of debit requests in order and return the closing balance.

    - A request whose non-zero key already belongs to an earlier *successful*
      request in this batch is a retry and is ignored (amount is irrelevant).
    - Key 0 means "no key" and is never deduplicated.
    - A debit larger than the current balance is declined; it leaves the balance
      unchanged and does not consume its key.
    """
    if len(keys) != len(amounts):
        raise ValueError("keys and amounts must have the same length")

    balance = opening_balance
    settled_keys: set[int] = set()

    for key, amount in zip(keys, amounts):
        if amount < 0:
            raise ValueError("debit amounts must be non-negative")
        if key != 0 and key in settled_keys:
            continue  # retry of a request that already went through
        if amount > balance:
            continue  # declined: no money moves and the key stays unused
        balance -= amount
        if key != 0:
            settled_keys.add(key)

    return balance
