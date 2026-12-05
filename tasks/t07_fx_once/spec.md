# CARD-618: amount to bill the cardholder

A card transaction arrives in the merchant's currency. Compute what we bill the
cardholder in the card's currency.

Inputs:
- `amount`: the transaction amount in minor units of `amount_ccy`. At most 1,000,000,000.
- `amount_ccy`, `card_ccy`: ISO 4217 numeric currency codes (e.g. 840 USD, 978 EUR,
  826 GBP, 392 JPY, 410 KRW).
- `rate_e6`: units of card currency per 1 unit of transaction currency, times 1,000,000.
  Between 1 and 100,000,000.

Return the amount to bill, in minor units of `card_ccy`.

Rules:
- If `amount_ccy == card_ccy`, bill `amount` exactly as is. No conversion and no fee,
  even if `rate_e6` isn't 1,000,000 (the rate feed sends whatever rate it used last).
- Otherwise convert once with `rate_e6`, rounding half up to a whole minor unit of
  the card currency, then add a 1% foreign transaction fee computed on that converted
  amount, also rounded half up to a whole minor unit.
- Minor units: every currency has 2 decimal places except JPY (392) and KRW (410),
  which have none. So 1,000 JPY is `amount = 1000`, and 10.00 USD is `amount = 1000`.
