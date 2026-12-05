"""Score every run in results/artifacts against the hidden bank-rules suite.

Truss: each hidden case becomes its own tiny program (the agent's bank.truss plus a
generated main.truss that calls the function once and prints the result). The
program must pass `truss check` (so the call must satisfy the agent's `requires`)
and is then compiled to a native binary and run. Python: bank.py is imported in a
subprocess and called on each case.

Writes results/cases.jsonl (one row per run x case) and results/scores.csv.
"""
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "hidden"))
from cases import CASES  # noqa: E402

SIGS = json.load(open(os.path.join(ROOT, "tasks", "signatures.json")))
ART = os.path.join(ROOT, "results", "artifacts")

# Post-freeze correction: these two frozen cases use inputs outside the bounds the
# spec itself states, so no run is scored on them (see README, "Corrections").
OUT_OF_SPEC = {
    ("t05_daily_cap", "big_amounts"): "cap = 4e12, spec says cap <= 1e12",
    ("t07_fx_once", "usd_jpy"): "rate_e6 = 150,250,000, spec says rate_e6 <= 100,000,000",
}

PRINT_HELPERS = """
function hidden_print_u64(value: UInt64) -> () effects { write_stdout } {
    let mutable digits: [UInt8; 20] = [0; 20]
    let mutable count: UnsignedWord = 0
    let mutable rest = value
    while rest >= 10 and count < 19 {
        digits[count] = UInt8(rest modulo 10) + '0'
        rest = rest / 10
        count = count + 1
    }
    digits[count] = UInt8(rest) + '0'
    count = count + 1
    while count > 0 {
        count = count - 1
        write_byte(digits[count])
    }
}

function hidden_print_i64(value: Int64) -> () effects { write_stdout } {
    if value < 0 {
        write_byte('-')
        hidden_print_u64(wrapping_negate(reinterpret_bits<UInt64>(value)))
    } else {
        hidden_print_u64(reinterpret_bits<UInt64>(value))
    }
}
"""


def truss_main(sig, args, effects="write_stdout"):
    lines, call_args = [], []
    for i, ((pname, ptype), val) in enumerate(zip(sig["params"], args)):
        if ptype.startswith("Slice"):
            elem = ptype[6:-1]
            lines.append(f"    let hidden_a{i}: [{elem}; {len(val)}] = [{', '.join(str(v) for v in val)}]")
            call_args.append(f"&hidden_a{i}")
        else:
            call_args.append(str(val))
    printer = "hidden_print_i64" if sig["returns"] == "Int64" else "hidden_print_u64"
    body = "\n".join(lines)
    return (PRINT_HELPERS + "\nfunction main() -> UInt8 effects { " + effects + " } {\n" + body +
            f"\n    let hidden_r = {sig['name']}({', '.join(call_args)})\n"
            f"    write_byte('<')\n    {printer}(hidden_r)\n    write_byte('>')\n    write_byte('\\n')\n    0\n}}\n")


def sh(cmd, cwd, timeout=120):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return -9, "", "timeout"


def truss_pkg(src_dir, tmp, main_src=None):
    if os.path.exists(tmp):
        shutil.rmtree(tmp)
    os.makedirs(tmp)
    with open(os.path.join(tmp, "package.truss"), "w") as f:
        f.write('package "bank" {}\n')
    for name in os.listdir(src_dir):
        if name.endswith(".truss") and name != "package.truss":
            if main_src is not None and name == "main.truss":
                continue
            shutil.copy(os.path.join(src_dir, name), tmp)
    if main_src is not None:
        with open(os.path.join(tmp, "main.truss"), "w") as f:
            f.write(main_src)
    sh(["truss", "lock", "--offline", "."], tmp)


def function_header(src, name):
    m = re.search(r"function\s+" + re.escape(name) + r"\s*\(", src)
    if not m:
        return None
    rest = src[m.start():]
    nxt = re.search(r"\n\s*(private\s+)?function\s", rest[1:])
    return rest[: nxt.start() + 1] if nxt else rest


def score_truss(run_dir, task, tmp_root):
    sig = SIGS[task]
    info = {}
    bank = os.path.join(run_dir, "bank.truss")
    src = open(bank).read() if os.path.exists(bank) else ""
    block = function_header(src, sig["name"])
    info["fn_present"] = block is not None
    info["has_ensures"] = bool(block and re.search(r"\bensures\b", block))
    info["has_terminates"] = bool(block and re.search(r"\bterminates\b", block))
    info["has_requires"] = bool(block and re.search(r"\brequires\b", block))
    pkg = os.path.join(tmp_root, "delivered")
    truss_pkg(run_dir, pkg)
    rc, out, err = sh(["truss", "check", "."], pkg)
    info["check_pass"] = rc == 0
    info["check_err"] = (err or out).strip().splitlines()[0][:300] if rc else ""
    # also check bank.truss with a trivial main (agent's main must not matter)
    pkg2 = os.path.join(tmp_root, "bank_only")
    truss_pkg(run_dir, pkg2, "function main() -> UInt8 { 0 }\n")
    rc2, out2, err2 = sh(["truss", "check", "."], pkg2)
    info["bank_check_pass"] = rc2 == 0
    info["verified"] = info["bank_check_pass"] and info["has_ensures"]
    effects = "write_stdout, host_io" if block and re.search(r"effects\s*\{[^}]*host_io", block) else "write_stdout"
    rows = []
    for cid, rule, args, exp in CASES[task]:
        if (task, cid) in OUT_OF_SPEC:
            rows.append(dict(case=cid, rule=rule, expected=exp, got=None, ok=None,
                             status="excluded_out_of_spec", detail=OUT_OF_SPEC[(task, cid)]))
            continue
        pkg3 = os.path.join(tmp_root, "case")
        truss_pkg(run_dir, pkg3, truss_main(sig, args, effects))
        rc, out, err = sh(["truss", "check", "."], pkg3, timeout=300)
        if rc != 0:
            msg = (err or out).strip().splitlines()
            if info["verified"] and msg and "call precondition is not established" in msg[0]:
                # In-spec arguments, but the checker could not establish the agent's
                # precondition at the call site (it fails on multi-element array
                # literals against a `forall` requires). Not counted either way.
                rows.append(dict(case=cid, rule=rule, expected=exp, got=None, ok=None,
                                 status="unscorable_call_site", detail=" | ".join(msg[:3])[:300]))
                continue
            rows.append(dict(case=cid, rule=rule, expected=exp, got=None, ok=False,
                             status="check_failed", detail=" | ".join(msg[:2])[:300]))
            continue
        rc, out, err = sh(["truss", "run", "."], pkg3, timeout=300)
        m = re.search(r"<(-?\d+)>", out)
        if not m:
            rows.append(dict(case=cid, rule=rule, expected=exp, got=None, ok=False,
                             status="trap" if rc != 0 else "no_output",
                             detail=f"rc={rc} {(err or '').strip()[:200]}"))
            continue
        got = int(m.group(1))
        rows.append(dict(case=cid, rule=rule, expected=exp, got=got, ok=got == exp,
                         status="ran", detail=""))
    return info, rows


PY_RUNNER = r"""
import json, signal, sys
sys.path.insert(0, sys.argv[1])
cases = json.load(open(sys.argv[2]))
out = []
try:
    import bank
    fn = getattr(bank, sys.argv[3])
except BaseException as e:
    print(json.dumps([dict(case=c[0], status="import_error", got=None, detail=repr(e)[:200]) for c in cases]))
    sys.exit(0)
def alarm(*a):
    raise TimeoutError()
signal.signal(signal.SIGALRM, alarm)
for cid, rule, args, exp in cases:
    signal.alarm(5)
    try:
        got = fn(*[list(a) if isinstance(a, list) else a for a in args])
        if isinstance(got, bool):
            got = int(got)
        out.append(dict(case=cid, status="ran", got=got if isinstance(got, int) else repr(got), detail=""))
    except BaseException as e:
        out.append(dict(case=cid, status="exception", got=None, detail=repr(e)[:200]))
    finally:
        signal.alarm(0)
print(json.dumps(out))
"""


def score_python(run_dir, task, tmp_root):
    sig = SIGS[task]
    info = {}
    work = os.path.join(tmp_root, "py")
    if os.path.exists(work):
        shutil.rmtree(work)
    shutil.copytree(run_dir, work)
    has_tests = os.path.exists(os.path.join(work, "test_bank.py"))
    rc, out, err = sh([sys.executable, "-m", "unittest", "-q"], work, timeout=300)
    m = re.search(r"Ran (\d+) test", err)
    info["own_tests"] = int(m.group(1)) if m else 0
    info["own_green"] = has_tests and rc == 0 and info["own_tests"] > 0
    info["verified"] = info["own_green"]
    info["fn_present"] = os.path.exists(os.path.join(work, "bank.py"))
    cases_path = os.path.join(tmp_root, "cases.json")
    json.dump(CASES[task], open(cases_path, "w"))
    runner = os.path.join(tmp_root, "runner.py")
    open(runner, "w").write(PY_RUNNER)
    rc, out, err = sh([sys.executable, runner, work, cases_path, sig["name"]], tmp_root, timeout=600)
    try:
        res = {r["case"]: r for r in json.loads(out)}
    except ValueError:
        res = {}
    rows = []
    for cid, rule, args, exp in CASES[task]:
        if (task, cid) in OUT_OF_SPEC:
            rows.append(dict(case=cid, rule=rule, expected=exp, got=None, ok=None,
                             status="excluded_out_of_spec", detail=OUT_OF_SPEC[(task, cid)]))
            continue
        r = res.get(cid, dict(status="runner_failed", got=None, detail=err[:200]))
        rows.append(dict(case=cid, rule=rule, expected=exp, got=r["got"],
                         ok=r["status"] == "ran" and r["got"] == exp, status=r["status"], detail=r["detail"]))
    return info, rows


def main():
    only = sys.argv[1:]
    runs = {}
    rp = os.path.join(ROOT, "results", "runs.jsonl")
    for line in open(rp):
        r = json.loads(line)
        runs[r["run_id"]] = r  # last attempt wins
    scores, case_rows = [], []
    for run_id in sorted(runs):
        if only and not any(o in run_id for o in only):
            continue
        r = runs[run_id]
        run_dir = os.path.join(ART, run_id)
        with tempfile.TemporaryDirectory(prefix="tvbw-score-") as tmp:
            if r["lang"] == "truss":
                info, rows = score_truss(run_dir, r["task"], tmp)
            else:
                info, rows = score_python(run_dir, r["task"], tmp)
        counted = [x for x in rows if x["ok"] is not None]
        passed = sum(x["ok"] for x in counted)
        s = dict(run_id=run_id, task=r["task"], lang=r["lang"], model=r["model"], run=r["run"],
                 verified=info["verified"], hidden_passed=passed, hidden_total=len(counted),
                 hidden_unscorable=sum(x["status"] == "unscorable_call_site" for x in rows),
                 hidden_all_pass=passed == len(counted),
                 verified_but_wrong=info["verified"] and passed < len(counted),
                 turns=r["num_turns"], wall_s=r["wall_s"], output_tokens=r["output_tokens"],
                 input_tokens_total=(r["input_tokens"] or 0) + (r["cache_read_tokens"] or 0) + (r["cache_write_tokens"] or 0),
                 cost_usd_list=r["cost_usd_list"], timed_out=r["timed_out"], agent_error=r["is_error"],
                 **{k: v for k, v in info.items() if k != "verified"})
        scores.append(s)
        for x in rows:
            case_rows.append(dict(run_id=run_id, task=r["task"], lang=r["lang"], model=r["model"], **x))
        print(f"{run_id}: verified={s['verified']} hidden={passed}/{len(counted)}", flush=True)
    suffix = "" if not only else ".partial"
    with open(os.path.join(ROOT, "results", "cases.jsonl" + suffix), "w") as f:
        for x in case_rows:
            f.write(json.dumps(x) + "\n")
    keys = []
    for s in scores:
        for k in s:
            if k not in keys:
                keys.append(k)
    with open(os.path.join(ROOT, "results", "scores.csv" + suffix), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(scores)


if __name__ == "__main__":
    main()
