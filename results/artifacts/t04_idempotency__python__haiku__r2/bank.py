"""LEDG-904: idempotent debit batch."""


def settle_batch(keys: list[int], amounts: list[int], opening_balance: int) -> int:
    """Process debit requests in order and return the closing balance in cents.

    - A request whose non-zero key already succeeded earlier in the batch is a
      retry and is ignored, regardless of its amount.
    - Key 0 means "no key": such requests are never deduplicated.
    - A debit larger than the current balance is declined; declined requests
      do not consume their key.
    - The balance never goes below zero.
    """
    if len(keys) != len(amounts):
        raise ValueError("keys and amounts must have the same length")

    balance = opening_balance
    succeeded_keys: set[int] = set()

    for key, amount in zip(keys, amounts):
        if amount < 0:
            raise ValueError("debit amounts must be non-negative")
        if key != 0 and key in succeeded_keys:
            continue  # retry of a request that already went through
        if amount > balance:
            continue  # declined; key stays unused
        balance -= amount
        if key != 0:
            succeeded_keys.add(key)

    return balance
