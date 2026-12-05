# LEDG-904: idempotent debit batch

Process a batch of debit requests, in order, against one account and return the
closing balance (cents).

Inputs: `keys[i]` and `amounts[i]` describe request `i` (same length, possibly empty);
`opening_balance` is the balance before the batch.

Rules:
- Each request carries a client idempotency key. If a request's key was already used
  by an earlier request in this batch that went through, the new request is a retry:
  it must not move money again.
- Retries are matched by key alone. If the retry has a different amount, it is still
  a retry and is ignored. The first successful request wins.
- Key `0` means the client sent no key. Requests with key 0 are never deduplicated.
- A debit larger than the current balance is declined and the balance is unchanged.
  A declined request does NOT use up its key: a later request with the same key is
  processed fresh (the client topped up and retried).
- The balance can never go below zero.
