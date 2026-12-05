# CARD-552: daily spend limit in the cardholder's time zone

Decide whether a new card spend fits the card's daily limit. Return `1` to approve
or `0` to decline.

Inputs:
- `times[i]`, `amounts[i]`: earlier approved spends on this card (UTC unix seconds,
  cents). Same length, possibly empty, not sorted.
- `new_time`, `new_amount`: the spend being authorized.
- `utc_offset_minutes`: the cardholder's offset from UTC in minutes
  (e.g. -300 for New York in winter, +330 for India, +345 for Nepal).
- `cap`: the daily limit in cents.

Rules:
- A "day" is the cardholder's local calendar day, midnight to midnight in their
  time zone, not the UTC day.
- Approve if the total of earlier approved spends on the same local day as the new
  spend, plus `new_amount`, is at most `cap` (spending exactly up to the cap is allowed).
- Every earlier spend on that local day counts, whatever order the times are in.
- All times are between 0 and 4,000,000,000. Amounts and the cap are at most
  1,000,000,000,000 each, and there are at most 1,000 earlier spends.
