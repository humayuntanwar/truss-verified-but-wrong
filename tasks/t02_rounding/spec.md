# STMT-77: show accrued interest in cents

Interest accrues in units of 1/10,000 of a currency unit (hundredths of a cent).
The statement shows cents. Write the conversion.

Input: `amount_e4`, a signed 64-bit amount in 1/10,000 units (so 12345 means 1.2345).
Return the amount in cents (1/100 units) as a signed 64-bit value.

Rules:
- Round to the nearest cent. Exact halves round to the even cent (banker's rounding),
  so 1.2350 shows as 1.24 and 1.2250 shows as 1.22.
- Negative amounts (interest we charge) round symmetrically: the result for `-x` is
  always the negative of the result for `x`.
- Any signed 64-bit input is possible, including the most negative one.
