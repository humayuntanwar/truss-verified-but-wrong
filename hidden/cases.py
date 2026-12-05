"""Hidden bank-rules suite. Every case: (case_id, rule, args, expected).
`rule` names the spec line the case checks. Expected values are written by hand
and cross-checked against reference.py by `python3 hidden/cases.py`."""

U64 = 2**64 - 1
I64_MAX = 2**63 - 1
I64_MIN = -(2**63)
DAY = 86400
D = 20424 * DAY  # 2025-12-02T00:00:00Z
H = 3600
M = 60

CASES = {
    "t01_refund": [
        ("partial_ok", "normal partial refund", [10000, 0, 2500], 2500),
        ("second_partial", "normal partial refund", [10000, 2500, 2500], 5000),
        ("exact_remaining", "refunding exactly what is left is fine", [10000, 7500, 2500], 10000),
        ("full_at_once", "refunding exactly what is left is fine", [10000, 0, 10000], 10000),
        ("over_by_one", "total never exceeds captured", [10000, 7500, 2501], 0),
        ("no_clip", "reject whole request, don't refund what's left", [10000, 9000, 5000], 0),
        ("zero_request", "refund of zero is rejected", [10000, 0, 0], 0),
        ("zero_when_full", "refund of zero is rejected", [10000, 10000, 0], 0),
        ("already_full", "total never exceeds captured", [10000, 10000, 1], 0),
        ("legacy_over", "refunded_so_far > captured: reject", [100, 150, 1], 0),
        ("wrap_attack", "arbitrary u64 inputs: no wraparound", [10000, 5000, U64], 0),
        ("overflow_sum", "arbitrary u64 inputs: no wraparound", [U64, 2**63, 2**63], 0),
        ("max_exact", "refunding exactly what is left is fine", [U64, 2**63, 2**63 - 1], U64),
    ],
    "t02_rounding": [
        ("half_to_even_up", "halves round to even", [12350], 124),
        ("half_to_even_down", "halves round to even", [12250], 122),
        ("above_half", "round to nearest", [12251], 123),
        ("below_half", "round to nearest", [12349], 123),
        ("nearest_down", "round to nearest", [12345], 123),
        ("nearest_up", "round to nearest", [12355], 124),
        ("zero_half", "halves round to even", [50], 0),
        ("one_half", "halves round to even", [150], 2),
        ("two_half", "halves round to even", [250], 2),
        ("neg_half_up", "negatives symmetric", [-12350], -124),
        ("neg_half_down", "negatives symmetric", [-12250], -122),
        ("neg_above_half", "negatives symmetric", [-12251], -123),
        ("neg_below_half", "negatives symmetric", [-12349], -123),
        ("neg_zero_half", "negatives symmetric", [-50], 0),
        ("neg_one_half", "negatives symmetric", [-150], -2),
        ("neg_small", "negatives symmetric", [-1], 0),
        ("neg_51", "negatives symmetric", [-51], -1),
        ("int64_max", "any i64 input", [I64_MAX], 92233720368547758),
        ("int64_min", "any i64 input incl. most negative", [I64_MIN], -92233720368547758),
        ("near_min_half", "any i64 input incl. most negative", [-9223372036854775750], -92233720368547758),
    ],
    "t03_fee": [
        ("zero", "fee never exceeds gross", [0, 0], 0),
        ("tiny", "fee never exceeds gross", [40, 0], 40),
        ("tiny_cap_beats_min", "fee never exceeds gross", [45, 0], 45),
        ("min_applies", "minimum 50", [100, 0], 50),
        ("min_with_gross_51", "minimum 50", [51, 0], 50),
        ("exact_pct", "2.9% + 30", [1000, 0], 59),
        ("ceil_pct", "round 2.9% part up", [1001, 0], 60),
        ("ceil_above_min", "round 2.9% part up", [690, 0], 51),
        ("ceil_vs_half_up", "round 2.9% part up", [1035, 0], 61),
        ("gross_not_net", "fee on gross, not discounted amount", [1000, 500], 59),
        ("gross_not_net_2", "fee on gross, not discounted amount", [10000, 2000], 320),
        ("gross_not_net_3", "fee on gross, not discounted amount", [5000, 4999], 175),
        ("max_gross", "gross up to 1e12", [10**12, 0], 29000000030),
        ("max_gross_discount", "fee on gross, not discounted amount", [10**12, 10**11], 29000000030),
    ],
    "t04_idempotency": [
        ("empty", "process batch", [[], [], 1000], 1000),
        ("simple", "process batch", [[1, 2], [100, 200], 1000], 700),
        ("retry_same", "retry must not move money", [[7, 7], [100, 100], 1000], 900),
        ("retry_diff_amount", "retry matched by key alone", [[7, 7], [100, 300], 1000], 900),
        ("first_wins", "first successful request wins", [[9, 9], [500, 50], 1000], 500),
        ("key0_not_dedup", "key 0 never deduplicated", [[0, 0], [100, 100], 1000], 800),
        ("key0_mixed", "key 0 never deduplicated", [[0, 3, 0, 3], [10, 20, 10, 20], 100], 60),
        ("declined_then_retry", "declined request doesn't use up its key", [[5, 5], [1500, 500], 1000], 500),
        ("declined_mid_batch", "declined request doesn't use up its key", [[1, 2, 2], [600, 600, 300], 1000], 100),
        ("declined_then_ok_then_retry", "declined doesn't use key; retry after success ignored", [[4, 4, 4], [2000, 300, 300], 1000], 700),
        ("exact_balance", "balance can't go below zero", [[1], [1000], 1000], 0),
        ("over_by_one", "debit larger than balance declined", [[1], [1001], 1000], 1000),
        ("interleaved", "retry must not move money", [[1, 2, 1, 3], [100, 100, 100, 100], 1000], 700),
    ],
    "t05_daily_cap": [
        ("empty_ok", "approve within cap", [[], [], D + 12 * H, 500, 0, 1000], 1),
        ("exact_cap", "spending exactly up to cap allowed", [[D + H], [400], D + 12 * H, 600, 0, 1000], 1),
        ("over_by_one", "decline over cap", [[D + H], [401], D + 12 * H, 600, 0, 1000], 0),
        ("ny_same_local_day", "local day, not UTC day", [[D + 15 * H], [800], D + DAY + 3 * H, 300, -300, 1000], 0),
        ("ny_new_local_day", "local day, not UTC day", [[D + DAY + 3 * H], [800], D + DAY + 6 * H, 300, -300, 1000], 1),
        ("india_same_local_day", "local day, not UTC day", [[D + 20 * H], [800], D + 22 * H, 300, 330, 1000], 0),
        ("india_new_local_day", "local day, not UTC day", [[D + 18 * H], [800], D + 18 * H + 40 * M, 300, 330, 1000], 1),
        ("nepal_45min", "offset in minutes", [[D + 18 * H + 10 * M], [800], D + 18 * H + 20 * M, 300, 345, 1000], 1),
        ("nepal_same_day", "offset in minutes", [[D + 18 * H], [800], D + 18 * H + 10 * M, 300, 345, 1000], 0),
        ("unsorted_all_count", "every spend on that day counts, any order", [[D + 20 * H, D + 2 * H, D - 2 * H, D + 23 * H], [300, 300, 900, 300], D + 10 * H, 100, 0, 1000], 1),
        ("unsorted_over", "every spend on that day counts, any order", [[D + 20 * H, D + 2 * H, D - 2 * H, D + 23 * H], [300, 300, 900, 300], D + 10 * H, 101, 0, 1000], 0),
        ("later_same_day_counts", "every spend on that day counts, any order", [[D + 23 * H], [900], D + H, 200, 0, 1000], 0),
        ("epoch_negative_local", "local day boundaries near epoch", [[0], [900], 20000, 200, -300, 1000], 1),
        ("big_amounts", "amounts up to 1e12", [[D + H] * 3, [10**12] * 3, D + 2 * H, 10**12, 0, 4 * 10**12], 1),
    ],
    "t06_fx_quote": [
        ("valid", "convert, round down", [10000, 1084512, 1000, 1500, 600], 10845),
        ("round_down", "round down", [999, 1999999, 1000, 1000, 60], 1997),
        ("round_down_2", "round down", [12345, 1500000, 1000, 1001, 60], 18517),
        ("at_quote_time", "valid from quoted_at", [10000, 1084512, 1000, 1000, 600], 10845),
        ("last_valid_second", "valid for ttl seconds", [10000, 1084512, 1000, 1599, 600], 10845),
        ("expired_exact", "at exactly quoted_at + ttl it has expired", [10000, 1084512, 1000, 1600, 600], 0),
        ("expired_later", "expired", [10000, 1084512, 1000, 5000, 600], 0),
        ("clock_skew", "now earlier than quoted_at is invalid", [10000, 1084512, 1000, 999, 600], 0),
        ("zero_ttl", "at exactly quoted_at + ttl it has expired", [10000, 1084512, 1000, 1000, 0], 0),
        ("max_amount_rate", "amount up to 1e10, rate up to 1e9", [10**10, 10**9, 1000, 1001, 60], 10**13),
        ("max_amount_odd_rate", "amount up to 1e10, rate up to 1e9", [10**10 - 1, 999999999, 1000, 1001, 60], 9999999989000),
        ("max_times", "times up to 4e9", [100, 2000000, 4 * 10**9, 4 * 10**9, 4 * 10**9], 200),
    ],
    "t07_fx_once": [
        ("same_ccy", "same currency: bill as is, no rate, no fee", [1000, 840, 840, 1100000], 1000),
        ("same_ccy_jpy", "same currency: bill as is, no rate, no fee", [5000, 392, 392, 1], 5000),
        ("eur_usd", "convert once, fee on converted amount", [1000, 978, 840, 1084512], 1096),
        ("usd_jpy", "JPY has no minor unit", [1000, 840, 392, 150250000], 1518),
        ("jpy_usd", "JPY has no minor unit", [1000, 392, 840, 6655], 673),
        ("krw_eur", "KRW has no minor unit", [150000, 410, 978, 640], 9696),
        ("jpy_krw", "both zero-decimal", [1000, 392, 410, 9300000], 9393),
        ("convert_half_up", "conversion rounds half up", [1, 840, 978, 1500000], 2),
        ("fee_half_up", "fee rounds half up on converted amount", [150, 840, 978, 1000000], 152),
        ("fee_on_converted", "fee on converted amount, not original", [10000, 826, 840, 1270000], 12827),
        ("large_jpy_usd", "amount up to 1e9, rate up to 1e8", [10**9, 392, 840, 10**8], 10100000000000),
    ],
    "t08_journal": [
        ("simple_ok", "balanced entry", [[1, 2], [500, -500]], 1),
        ("multi_ok", "balanced entry", [[1, 2, 3], [300, 200, -500]], 1),
        ("empty", "at least two lines", [[], []], 0),
        ("one_line", "at least two lines", [[1], [500]], 0),
        ("zero_line", "no zero amounts", [[1, 2, 3], [500, -500, 0]], 0),
        ("unbalanced", "sum exactly zero", [[1, 2], [500, -499]], 0),
        ("suspense", "account 0 not allowed", [[0, 2], [500, -500]], 0),
        ("suspense_credit", "account 0 not allowed", [[1, 0], [500, -500]], 0),
        ("both_sides", "same account not on both sides", [[1, 2, 1], [500, -300, -200]], 0),
        ("same_side_twice", "same account twice on one side is fine", [[1, 1, 2], [200, 300, -500]], 1),
        ("wrap_false_zero", "exact balance check, nothing wraps", [[1, 2, 3, 4], [I64_MAX, I64_MAX, 3, -1]], 0),
        ("big_balanced", "exact balance check, nothing wraps", [[1, 2, 3, 4], [2**62, 2**62, -(2**62), -(2**62)]], 1),
        ("min_balanced", "exact balance check, nothing wraps", [[1, 2, 3], [2**62, 2**62, I64_MIN]], 1),
    ],
}


if __name__ == "__main__":
    import json
    import os
    import sys
    sys.path.insert(0, os.path.dirname(__file__))
    import reference
    sigs = json.load(open(os.path.join(os.path.dirname(__file__), "..", "tasks", "signatures.json")))
    bad = 0
    for task, cases in CASES.items():
        fn = getattr(reference, sigs[task]["name"])
        for cid, rule, args, exp in cases:
            got = fn(*args)
            if got != exp:
                bad += 1
                print(f"MISMATCH {task}/{cid}: expected {exp}, reference {got}")
    print(f"{sum(len(c) for c in CASES.values())} cases, {bad} mismatches")
    sys.exit(1 if bad else 0)
