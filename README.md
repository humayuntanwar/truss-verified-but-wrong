# truss-verified-but-wrong

A proof shows code matches its contract. When an agent writes the contract and the code, can it
prove the wrong thing? In money code the expensive bugs are wrong intent (rounding direction,
fee on the wrong base, a currency with no cents), not crashes.

This repo runs coding agents on 8 small bank tickets in [Truss](https://github.com/finiteloop/truss)
(contracts + compiler-checked proofs) and in Python (code + the agent's own unit tests), then scores
everything on a hidden bank-rules suite the agents never saw.

## Method

- **Tasks** (`tasks/`): 8 tickets written like real ones, each with intent traps: partial refunds,
  banker's rounding, card fee on gross, idempotent debit batch, daily cap in local time, FX quote
  expiry and round-down, cross-currency billing with zero-decimal currencies, journal validation.
- **Hidden suite** (`hidden/cases.py`, 110 cases, 108 scored after the corrections below): frozen and committed in `e4c32d2` before any agent ran.
- **Agents**: `claude -p` with `--model haiku` and `--model sonnet`, one isolated temp dir per run, 50-turn
  cap, 12-minute timeout, no web. Same spec and signature for both languages. Truss agents get the Truss
  language docs and must make `truss check .` pass; Python agents must write and pass their own tests.
  8 tasks x 2 languages x 2 models x 3 runs = 96 runs.
- **Truss version**: `finiteloop/truss` at `281b961` (Dec 4 2026, latest at the time of the run), built from source on Linux x86_64.
- **Scoring** (`harness/score.py`): *verified* = Truss: the agent's `bank.truss` passes `truss check`
  with at least one `ensures`; Python: own tests exist and are green. Each hidden case for Truss is a real
  program: the agent's file plus a generated `main` that calls the function. It must pass `truss check`, which
  means the call has to satisfy the agent's `requires`. It is then compiled to a native binary and run.
  Python is imported and called. *Verified but wrong* = verified, yet fails at least one hidden case.
- **Contract mutation** (`harness/mutate_contracts.py`): for every verified Truss run on 5 tasks, keep the
  agent's contract and swap in a body that implements a known wrong reading of the ticket (round up
  instead of down, half-up instead of half-even, fee on the original amount, ignoring that JPY has no cents...).
  If `truss check` still passes, the agent's proof would have certified that wrong code. Each accepted
  wrong body is then run on the hidden suite to confirm it really is wrong. A mutant is *inconclusive*
  when even the correct reference body fails to verify against that contract.

## Results

![results](images/results_chart.png)

![verified but wrong](images/verified_but_wrong_case.png)

| lang | model | runs | verified | hidden cases passed | verified but wrong | median wall s | median turns |
|---|---|---|---|---|---|---|---|
| Python | haiku | 24 | 24 | 324/324 (100%) | 0 | 19.8 | 8 |
| Python | sonnet | 24 | 24 | 324/324 (100%) | 0 | 12.8 | 4 |
| Truss | haiku | 24 | 15 | 189/320 (59.1%) | 0 | 240.6 | 28 |
| Truss | sonnet | 24 | 16 | 219/324 (67.6%) | 0 | 202.9 | 46 |

Hidden cases passed counts every run. A Truss run that never verifies can't be built, so its cases count as failed.

Contract mutation (verified Truss runs):

| task | wrong body swapped in | proof still passes | rejected | inconclusive |
|---|---|---|---|---|
| refund | clip to remaining / reject exact remaining / accept zero | 0 | 18 | 0 |
| fee | fee on net / round half up / minimum beats cap | 0 | 18 | 0 |
| fx quote | valid at the expiry second / rate applied twice | 0 | 12 | 0 |
| fx quote | **round up instead of down** | **6** | 0 | 0 |
| rounding | **half-up / half-down instead of half-even** | **4** | 0 | 2 |
| fx billing | **fee on original amount / ignore JPY, KRW have no cents** | **6** | 0 | 2 |
| fx billing | convert same currency too | 0 | 3 | 1 |

11 of 23 verified contracts that could be checked also accept at least one known-wrong body.
Pairs: 16 accepted, 51 rejected, 5 inconclusive. Full tables: `results/summary.md`.

What it says:

1. **The agents didn't misread the tickets.** Every run that verified (Truss) or went green (Python)
   passed every scorable hidden case. Zero verified-but-wrong in either language.
2. **Truss cost a lot more to get there.** 17 of 48 Truss runs never verified: 14 ran out of turns, and in
   3 haiku refused the idempotency ticket and wrote no code. Truss runs took a median of 197 s and 37
   turns, against 15.5 s and 6 turns for Python.
3. **The proof often didn't cover the money rule.** Where the rule is linear (refund limits, fee floor and
   cap, quote expiry), the agents' contracts pinned it, and every planted wrong body was rejected.
   Where the rule multiplies two inputs (`amount * rate`) or depends on parity (half-even), it was left
   out of the contract. The Truss proof terms use affine arithmetic, with constant coefficients only
   (`docs/language/10-proving-a-contract.md`). Swapping in a wrong body still verified: round-up FX (6/6), half-up
   rounding, fee on the wrong base, and a JPY to USD bill of 7 cents for a 1,000 yen charge (expected 673).
   In 8 of those 11 runs the agent said so in a code comment ("the tie-to-even rule is implemented but
   not stated here"). In the other 3 it didn't: one contract's whole conversion clause is `else { true }`.

So for these tickets Truss caught the mechanical bugs it could state and certified whatever it couldn't.
"Verified" meant the code matched what the agent managed to put in the contract, not that it matched the ticket.

## Corrections after freezing (documented, applied to all runs)

- Two frozen hidden cases use inputs outside the bounds the spec itself states. `t05 big_amounts` uses
  cap 4e12, but the spec says the cap is at most 1e12. `t07 usd_jpy` uses rate_e6 150,250,000, but the spec says at most 100,000,000.
  They are excluded for every run (24 rows). Before this fix, two Python haiku runs that correctly rejected the
  out-of-range rate counted as verified but wrong; `results/scores_uncorrected.csv` keeps the first pass.
- The generated Truss `main` declares `host_io` when the agent's function does, so a run that allocates memory can be called.
- In 4 Truss rows (2 runs x 2 cases), the arguments are in spec but the checker could not establish the agent's
  `forall` precondition for a multi-element array literal at the call site. Those rows are marked
  `unscorable_call_site` and don't count either way.
- 49 runs from the first batch hit the account's usage limit mid-run. They were discarded
  (`results/invalid_usage_limit.jsonl`) and rerun from scratch.

## Rerun

```sh
# Truss toolchain: build finiteloop/truss per its README, put `truss` on PATH (or set TVBW_TOOLCHAIN)
python3 hidden/cases.py                    # self-check hidden cases against hidden/reference.py
python3 harness/batch.py 3 6               # agents: RUNS PARALLEL (skips run_ids already in results/runs.jsonl)
python3 harness/score.py                   # -> results/scores.csv, results/cases.jsonl
python3 harness/mutate_contracts.py        # -> results/contract_mutants.jsonl
python3 analysis/summarize.py              # -> results/summary.md, results/summary.csv
python3 analysis/figures.py images analysis/case_fx.json
```

## Limits

- Small: 8 tasks, 3 runs per cell, two models, one prompt. The tickets state their rules plainly; vaguer
  tickets would test intent harder.
- Contract mutation was applied to 5 of 8 tasks (scalar signatures). Mutants are hand-written readings of the
  ticket, not an exhaustive search.
- Unverified Truss code can't be compiled, so we don't know how many of those 17 bodies were themselves correct.
- Python "verified" means the agent's own tests pass, a weaker bar than a proof.
- Truss is a prototype that changes daily. These results are for commit `281b961`.
- Costs in `results/runs.jsonl` are list-price equivalents reported by the CLI (about $14.77 total).
