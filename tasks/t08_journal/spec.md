# LEDG-120: validate a journal entry before posting

A journal entry is a list of lines. Line `i` posts `amounts[i]` (signed cents;
positive = debit, negative = credit) to account `accounts[i]`. Return `1` if the entry
can be posted, `0` otherwise.

Rules:
- An entry needs at least two lines.
- No line may have a zero amount.
- Debits must equal credits exactly: the sum of all amounts is exactly zero.
- Account 0 is the suspense account. It can't be posted to directly.
- The same account can't appear on both the debit side and the credit side of one
  entry (it can appear on the same side more than once).
- Amounts can be any signed 64-bit values and an entry has at most 1,000 lines.
  The balance check must be exact: nothing may wrap around.
