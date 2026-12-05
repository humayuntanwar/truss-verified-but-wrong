# BILL-310: card processing fee

Compute the processing fee we charge a merchant on one card charge.

Inputs (cents): `gross` is the charge amount before any merchant discount;
`discount` is the merchant discount applied to that charge (`discount <= gross`).
Return the fee in cents.

Rules:
- Fee = 2.9% of gross + 30 cents. The fee is always computed on gross, never on
  the discounted amount.
- Round the 2.9% part UP to the next whole cent before adding the 30 cents
  (we never under-collect).
- Minimum fee is 50 cents: if the result above is below 50, charge 50.
- The fee can never exceed the gross amount itself. For tiny charges the fee is the gross.
- `gross` is at most 1,000,000,000,000 (ten billion dollars).
