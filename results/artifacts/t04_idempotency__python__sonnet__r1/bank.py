def settle_batch(keys: list[int], amounts: list[int], opening_balance: int) -> int:
    balance = opening_balance
    used = set()
    for key, amount in zip(keys, amounts):
        if key != 0 and key in used:
            continue  # retry of a successful request
        if amount < 0 or amount > balance:
            continue  # declined (invalid or insufficient); key not consumed
        balance -= amount
        if key != 0:
            used.add(key)
    return balance
