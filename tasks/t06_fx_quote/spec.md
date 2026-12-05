# FX-219: convert using a locked FX quote

A customer locked an FX quote earlier. Convert their amount using it, if it's still valid.

Inputs:
- `amount`: source amount in minor units (cents). At most 10,000,000,000.
- `rate_e6`: units of target currency per 1 unit of source currency, times 1,000,000
  (so 1.084512 is 1084512). At most 1,000,000,000.
- `quoted_at`, `now`: unix seconds. `ttl_seconds`: how long the quote lives.
  All three are between 0 and 4,000,000,000.

Both currencies have 2 decimal places. Return the target amount in minor units, or `0`
if the quote is not valid.

Rules:
- Round the converted amount DOWN to a whole minor unit (never pay out more than
  the rate implies).
- A quote is valid for `ttl_seconds` seconds starting at `quoted_at`. At exactly
  `quoted_at + ttl_seconds` it has expired.
- If `now` is earlier than `quoted_at` (clock skew between services), the quote is
  not valid.
