def settle_batch(keys: list[int], amounts: list[int], opening_balance: int) -> int:
    balance = opening_balance
    used = set()
    for key, amt in zip(keys, amounts):
        if key != 0 and key in used:
            continue
        if amt < 0 or amt > balance:
            continue  # declined; key not consumed
        balance -= amt
        if key != 0:
            used.add(key)
    return balance
