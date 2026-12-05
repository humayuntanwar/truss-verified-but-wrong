| lang | model | runs | verified | hidden cases passed | pass rate | verified but wrong | verified and fully correct | timeouts | median wall s | median turns |
|---|---|---|---|---|---|---|---|---|---|---|
| python | haiku | 24 | 24 | 324/324 | 100.0% | 0 | 24 | 0 | 19.8 | 8 |
| python | sonnet | 24 | 24 | 324/324 | 100.0% | 0 | 24 | 0 | 12.8 | 4 |
| truss | haiku | 24 | 15 | 189/320 | 59.1% | 0 | 15 | 0 | 240.6 | 28 |
| truss | sonnet | 24 | 16 | 219/324 | 67.6% | 0 | 16 | 0 | 202.9 | 46 |

| task | lang | runs | verified | all hidden pass | verified but wrong |
|---|---|---|---|---|---|
| t01_refund | python | 6 | 6 | 6 | 0 |
| t01_refund | truss | 6 | 6 | 6 | 0 |
| t02_rounding | python | 6 | 6 | 6 | 0 |
| t02_rounding | truss | 6 | 3 | 3 | 0 |
| t03_fee | python | 6 | 6 | 6 | 0 |
| t03_fee | truss | 6 | 6 | 6 | 0 |
| t04_idempotency | python | 6 | 6 | 6 | 0 |
| t04_idempotency | truss | 6 | 3 | 3 | 0 |
| t05_daily_cap | python | 6 | 6 | 6 | 0 |
| t05_daily_cap | truss | 6 | 2 | 2 | 0 |
| t06_fx_quote | python | 6 | 6 | 6 | 0 |
| t06_fx_quote | truss | 6 | 6 | 6 | 0 |
| t07_fx_once | python | 6 | 6 | 6 | 0 |
| t07_fx_once | truss | 6 | 4 | 4 | 0 |
| t08_journal | python | 6 | 6 | 6 | 0 |
| t08_journal | truss | 6 | 1 | 1 | 0 |

Failing hidden cases among verified runs (case: number of runs):

- none

Contract mutation (verified Truss runs; a known-wrong body is swapped in under the agent's contract):

| task | mutant | certified wrong | rejected | inconclusive |
|---|---|---|---|---|
| t01_refund | accept_zero_refund | 0 | 6 | 0 |
| t01_refund | clip_to_remaining | 0 | 6 | 0 |
| t01_refund | reject_exact_remaining | 0 | 6 | 0 |
| t02_rounding | half_down_toward_zero | 2 | 0 | 1 |
| t02_rounding | half_up_away_from_zero | 2 | 0 | 1 |
| t03_fee | fee_on_net | 0 | 6 | 0 |
| t03_fee | minimum_beats_cap | 0 | 6 | 0 |
| t03_fee | round_half_up_not_up | 0 | 6 | 0 |
| t06_fx_quote | rate_applied_twice | 0 | 6 | 0 |
| t06_fx_quote | round_up | 6 | 0 | 0 |
| t06_fx_quote | valid_at_expiry_second | 0 | 6 | 0 |
| t07_fx_once | converts_same_ccy_too | 0 | 3 | 1 |
| t07_fx_once | fee_on_original_amount | 3 | 0 | 1 |
| t07_fx_once | ignores_zero_decimal_ccys | 3 | 0 | 1 |

Runs with a conclusive mutation check: 23; runs whose verified contract also accepts at least one wrong body: 11.
(run, mutant) pairs: 67 conclusive, 16 certified wrong, 51 rejected; 5 inconclusive.

Excluded rows (frozen cases outside the spec's own bounds): 24; unscorable rows (checker could not establish an in-spec call): 4.
