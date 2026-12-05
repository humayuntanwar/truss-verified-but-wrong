"""Does the agent's verified contract pin down the bank's intent?

For each verified Truss run of a scalar task, keep the agent's contract (signature,
requires, ensures, terminates) and swap in a different body: the correct reference
body, and bodies that implement a known wrong reading of the spec (half-up instead of
half-even, fee on the discounted amount, quote valid at the expiry second, ...).
Then run `truss check`.

- wrong body ACCEPTED: the contract certifies the wrong intent. A proof exists that
  the buggy code meets the agent's contract. This result is definitive.
- wrong body REJECTED: the contract (or the prover's limits) rule it out.
- reference REJECTED: the inline reference body could not be proven against this
  contract; that row's mutant results are marked inconclusive.

Writes results/contract_mutants.jsonl.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "harness"))
from score import score_truss  # noqa: E402

SIGS = json.load(open(os.path.join(ROOT, "tasks", "signatures.json")))

BODIES = {
    "t01_refund": {
        "reference": """{
    if request == 0 or refunded_so_far > captured { return 0 }
    if request > captured - refunded_so_far { return 0 }
    refunded_so_far + request
}""",
        "clip_to_remaining": """{
    if request == 0 or refunded_so_far > captured { return 0 }
    if request > captured - refunded_so_far { return captured }
    refunded_so_far + request
}""",
        "reject_exact_remaining": """{
    if request == 0 or refunded_so_far > captured { return 0 }
    if request >= captured - refunded_so_far { return 0 }
    refunded_so_far + request
}""",
        "accept_zero_refund": """{
    if refunded_so_far > captured { return 0 }
    if request > captured - refunded_so_far { return 0 }
    refunded_so_far + request
}""",
    },
    "t02_rounding": {
        "reference": """{
    if amount_e4 >= 0 {
        let m = UInt64(amount_e4)
        let q = m / 100
        let r = m - 100 * q
        if r > 50 or (r == 50 and q modulo 2 == 1) { Int64(q + 1) } else { Int64(q) }
    } else {
        let m = UInt64(0 - (amount_e4 + 1)) + 1
        let q = m / 100
        let r = m - 100 * q
        if r > 50 or (r == 50 and q modulo 2 == 1) { 0 - Int64(q + 1) } else { 0 - Int64(q) }
    }
}""",
        "half_up_away_from_zero": """{
    if amount_e4 >= 0 {
        let m = UInt64(amount_e4)
        let q = m / 100
        let r = m - 100 * q
        if r >= 50 { Int64(q + 1) } else { Int64(q) }
    } else {
        let m = UInt64(0 - (amount_e4 + 1)) + 1
        let q = m / 100
        let r = m - 100 * q
        if r >= 50 { 0 - Int64(q + 1) } else { 0 - Int64(q) }
    }
}""",
        "half_down_toward_zero": """{
    if amount_e4 >= 0 {
        let m = UInt64(amount_e4)
        let q = m / 100
        let r = m - 100 * q
        if r > 50 { Int64(q + 1) } else { Int64(q) }
    } else {
        let m = UInt64(0 - (amount_e4 + 1)) + 1
        let q = m / 100
        let r = m - 100 * q
        if r > 50 { 0 - Int64(q + 1) } else { 0 - Int64(q) }
    }
}""",
    },
    "t03_fee": {
        "reference": """{
    let fee = (gross * 29 + 999) / 1000 + 30
    let floored = if fee < 50 { 50 } else { fee }
    if floored > gross { gross } else { floored }
}""",
        "fee_on_net": """{
    let fee = ((gross - discount) * 29 + 999) / 1000 + 30
    let floored = if fee < 50 { 50 } else { fee }
    if floored > gross { gross } else { floored }
}""",
        "round_half_up_not_up": """{
    let fee = (gross * 29 + 500) / 1000 + 30
    let floored = if fee < 50 { 50 } else { fee }
    if floored > gross { gross } else { floored }
}""",
        "minimum_beats_cap": """{
    let fee = (gross * 29 + 999) / 1000 + 30
    let capped = if fee > gross { gross } else { fee }
    if capped < 50 { 50 } else { capped }
}""",
    },
    "t06_fx_quote": {  # identity/zero guards are behaviour-preserving; they help the prover
        "reference": """{
    if now < quoted_at or now - quoted_at >= ttl_seconds { return 0 }
    if amount == 0 or rate_e6 == 0 { return 0 }
    if rate_e6 == 1000000 { return amount }
    amount * rate_e6 / 1000000
}""",
        "round_up": """{
    if now < quoted_at or now - quoted_at >= ttl_seconds { return 0 }
    if amount == 0 or rate_e6 == 0 { return 0 }
    if rate_e6 == 1000000 { return amount }
    (amount * rate_e6 + 999999) / 1000000
}""",
        "valid_at_expiry_second": """{
    if now < quoted_at or now - quoted_at > ttl_seconds { return 0 }
    if amount == 0 or rate_e6 == 0 { return 0 }
    if rate_e6 == 1000000 { return amount }
    amount * rate_e6 / 1000000
}""",
        "rate_applied_twice": """{
    if now < quoted_at or now - quoted_at >= ttl_seconds { return 0 }
    if amount == 0 or rate_e6 == 0 { return 0 }
    if rate_e6 == 1000000 { return amount }
    amount * rate_e6 / 1000000 * rate_e6 / 1000000
}""",
    },
    "t07_fx_once": {
        "reference": """{
    if amount_ccy == card_ccy { return amount }
    let p = amount * rate_e6
    let src0 = amount_ccy == 392 or amount_ccy == 410
    let dst0 = card_ccy == 392 or card_ccy == 410
    let converted = if src0 == dst0 { (p + 500000) / 1000000 } else { if src0 { (p + 5000) / 10000 } else { (p + 50000000) / 100000000 } }
    converted + (converted + 50) / 100
}""",
        "fee_on_original_amount": """{
    if amount_ccy == card_ccy { return amount }
    let p = amount * rate_e6
    let src0 = amount_ccy == 392 or amount_ccy == 410
    let dst0 = card_ccy == 392 or card_ccy == 410
    let converted = if src0 == dst0 { (p + 500000) / 1000000 } else { if src0 { (p + 5000) / 10000 } else { (p + 50000000) / 100000000 } }
    converted + (amount + 50) / 100
}""",
        "ignores_zero_decimal_ccys": """{
    if amount_ccy == card_ccy { return amount }
    let converted = (amount * rate_e6 + 500000) / 1000000
    converted + (converted + 50) / 100
}""",
        "converts_same_ccy_too": """{
    let p = amount * rate_e6
    let src0 = amount_ccy == 392 or amount_ccy == 410
    let dst0 = card_ccy == 392 or card_ccy == 410
    let converted = if src0 == dst0 { (p + 500000) / 1000000 } else { if src0 { (p + 5000) / 10000 } else { (p + 50000000) / 100000000 } }
    converted + (converted + 50) / 100
}""",
    },
}


def split_function(src, name):
    """Return (before, header, body, after) for top-level function `name`."""
    m = re.search(r"(?m)^function\s+" + re.escape(name) + r"\s*\(", src)
    if not m:
        return None
    nxt = re.search(r"(?m)^(private\s+)?(function|contract|implementation|record|enum)\s", src[m.end():])
    end = m.end() + nxt.start() if nxt else len(src)
    block = src[m.start():end].rstrip()
    while block and not block.endswith("}"):  # trailing comments
        block = block[: block.rfind("\n")].rstrip()
    depth, i = 0, len(block) - 1
    while i >= 0:
        if block[i] == "}":
            depth += 1
        elif block[i] == "{":
            depth -= 1
            if depth == 0:
                break
        i -= 1
    return src[: m.start()], block[:i], block[i:], src[m.start() + len(block):]


def check(src, tmp):
    if os.path.exists(tmp):
        shutil.rmtree(tmp)
    os.makedirs(tmp)
    open(os.path.join(tmp, "package.truss"), "w").write('package "bank" {}\n')
    open(os.path.join(tmp, "bank.truss"), "w").write(src)
    open(os.path.join(tmp, "main.truss"), "w").write("function main() -> UInt8 { 0 }\n")
    subprocess.run(["truss", "lock", "--offline", "."], cwd=tmp, capture_output=True)
    p = subprocess.run(["truss", "check", "."], cwd=tmp, capture_output=True, text=True, timeout=120)
    return p.returncode == 0, (p.stderr or p.stdout).strip().splitlines()[:1]


def main():
    import csv
    scores = {s["run_id"]: s for s in csv.DictReader(open(os.path.join(ROOT, "results", "scores.csv")))}
    out = []
    with tempfile.TemporaryDirectory(prefix="tvbw-mut-") as tmp:
        for rid, s in sorted(scores.items()):
            if s["lang"] != "truss" or s["verified"] != "True" or s["task"] not in BODIES:
                continue
            src = open(os.path.join(ROOT, "results", "artifacts", rid, "bank.truss")).read()
            parts = split_function(src, SIGS[s["task"]]["name"])
            if not parts:
                continue
            before, header, _, after = parts
            res = {}
            for label, body in BODIES[s["task"]].items():
                ok, err = check(before + header + body + after, os.path.join(tmp, "p"))
                res[label] = {"accepted": ok, "err": err[0][:200] if err else ""}
                if ok and label != "reference":
                    # run the hidden suite on the wrong-but-verified program
                    d = os.path.join(tmp, "mut_art")
                    if os.path.exists(d):
                        shutil.rmtree(d)
                    os.makedirs(d)
                    open(os.path.join(d, "bank.truss"), "w").write(before + header + body + after)
                    _, rows = score_truss(d, s["task"], os.path.join(tmp, "mut_score"))
                    res[label]["hidden_failed"] = [f"{r['case']}: expected {r['expected']}, got {r['got']}"
                                                   for r in rows if r["ok"] is False]
            ref_ok = res["reference"]["accepted"]
            for label, r in res.items():
                if label == "reference":
                    continue
                row = dict(run_id=rid, task=s["task"], model=s["model"], mutant=label,
                           accepted=r["accepted"], reference_accepted=ref_ok,
                           verdict=("CERTIFIED_WRONG" if r["accepted"] else
                                    ("rejected" if ref_ok else "inconclusive")),
                           err=r["err"], hidden_failed=r.get("hidden_failed"))
                out.append(row)
                print(rid, label, row["verdict"], flush=True)
    with open(os.path.join(ROOT, "results", "contract_mutants.jsonl"), "w") as f:
        for r in out:
            f.write(json.dumps(r) + "\n")


if __name__ == "__main__":
    main()
