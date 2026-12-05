def to_cents(amount_e4: int) -> int:
    """Convert 1/10,000 units to cents, rounding half to even, symmetric for negatives."""
    sign = -1 if amount_e4 < 0 else 1
    q, r = divmod(abs(amount_e4), 100)
    if r > 50 or (r == 50 and q % 2 == 1):
        q += 1
    return sign * q
