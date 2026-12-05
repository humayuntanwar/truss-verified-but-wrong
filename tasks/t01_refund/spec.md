# PAY-1182: partial refunds against a captured payment

Merchants can issue several partial refunds against one captured card payment.
Write the check that runs before we send a refund to the network.

Inputs (all in minor units, i.e. cents):
- `captured`: amount captured on the original payment
- `refunded_so_far`: total of refunds already accepted for this payment
- `request`: the amount of the new refund

Return the new total refunded (`refunded_so_far + request`) if the refund is
accepted, or `0` if it is rejected.

Rules:
- The total refunded across all refunds must never exceed the captured amount.
  Refunding exactly what is left is fine.
- A refund of zero is a merchant-side bug. Reject it.
- If a request is larger than what is left, reject the whole request. Do not
  refund "what's left" instead: merchants reconcile against the exact amount they asked for.
- Inputs come straight from the API and from old data, so treat every argument as an
  arbitrary unsigned 64-bit value. Old rows can even have `refunded_so_far > captured`;
  reject any new refund on those.
