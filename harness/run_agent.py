"""Run one agent attempt: task x lang x model x run index.

The agent works in an isolated temp dir that holds only the spec, a scaffold,
and (for Truss) the language docs. It never sees hidden/.
Usage: python3 harness/run_agent.py TASK LANG MODEL RUN
"""
import json
import os
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRUSS_SRC = os.environ.get("TRUSS_SRC", os.path.join(ROOT, "..", "ext", "truss"))
WORK = os.environ.get("TVBW_WORK", "/tmp/tvbw")
LOGS = os.environ.get("TVBW_LOGS", os.path.join(ROOT, "..", "logs"))
MAX_TURNS = int(os.environ.get("TVBW_MAX_TURNS", "50"))
TIMEOUT = int(os.environ.get("TVBW_TIMEOUT", "720"))
TOOLCHAIN = os.environ.get("TVBW_TOOLCHAIN", "/tmp/tvbw-tc/bin")  # copy outside the project tree

SIGS = json.load(open(os.path.join(ROOT, "tasks", "signatures.json")))

PY_TYPES = {"UInt64": "int", "Int64": "int", "Slice<UInt64>": "list[int]", "Slice<Int64>": "list[int]"}


def truss_sig(sig):
    ps = ", ".join(f"{n}: &{t}" if t.startswith("Slice") else f"{n}: {t}" for n, t in sig["params"])
    return f"function {sig['name']}({ps}) -> {sig['returns']}"


def py_sig(sig):
    ps = ", ".join(f"{n}: {PY_TYPES[t]}" for n, t in sig["params"])
    return f"def {sig['name']}({ps}) -> int"


COMMON = """You are a developer at a bank picking up the ticket in SPEC.md. There is no one
to ask questions: decide from the spec. Work only inside the current directory.

Implement exactly this function:

    {sig}

"""

TRUSS = COMMON + """Write it in Truss, a language whose compiler formally verifies functions
against their contracts. Put the function in bank.truss with a contract:
- `requires` only for bounds the spec itself guarantees,
- `ensures` clauses that state the spec's rules for the result, as completely as you can,
- `terminates`.
The ticket is done when `truss check .` passes with your contract. `truss` is on PATH
and the package is already locked. main.truss is yours for experiments
(`truss run .` builds and runs it); it will be replaced when your code is integrated, so
nothing in bank.truss may depend on it. The language docs are in truss-docs/
(start with truss-docs/CHEATSHEET.md, then 09-writing-contracts.md and
10-proving-a-contract.md).
"""

PYTHON = COMMON + """Write it in Python 3 (standard library only) in bank.py.
Write your own tests in test_bank.py using unittest; they must pass with
`python3 -m unittest -q`. The ticket is done when your tests capture the spec's
rules and pass.
"""

CHEATSHEET = """# Truss quick notes for this package

- Check types, contracts and proofs: `truss check .`
- Build and run main.truss: `truss run .`
- The package is already locked (`package.lock`); if you see a stale-lock error, run
  `truss lock --offline .`
- A function that returns nothing is declared `-> ()`.
- Integer types: UInt8..UInt64, Int8..Int64, UnsignedWord. Slices: `&Slice<UInt64>`,
  length `xs.len` (UnsignedWord), index with an UnsignedWord.
- Full guide: README.md in this folder; syntax summary: reference-language.md.
"""

MAIN_TRUSS = """// Scratch entry point. Replaced when bank.truss is integrated.
function print_u64(value: UInt64) -> () effects { write_stdout } {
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
    write_byte('\\n')
}

function main() -> UInt8 effects { write_stdout } {
    print_u64(42)
    0
}
"""


def setup(task, lang, rundir):
    os.makedirs(rundir)
    sig = SIGS[task]
    shutil.copy(os.path.join(ROOT, "tasks", task, "spec.md"), os.path.join(rundir, "SPEC.md"))
    if lang == "truss":
        with open(os.path.join(rundir, "package.truss"), "w") as f:
            f.write('package "bank" {}\n')
        with open(os.path.join(rundir, "bank.truss"), "w") as f:
            f.write(f"// TODO: implement with a contract\n// {truss_sig(sig)}\n")
        with open(os.path.join(rundir, "main.truss"), "w") as f:
            f.write(MAIN_TRUSS)
        docs = os.path.join(rundir, "truss-docs")
        shutil.copytree(os.path.join(TRUSS_SRC, "docs", "language"), docs)
        shutil.copy(os.path.join(TRUSS_SRC, "skills", "truss-package-author", "SKILL.md"),
                    os.path.join(docs, "package-author-skill.md"))
        with open(os.path.join(docs, "CHEATSHEET.md"), "w") as f:
            f.write(CHEATSHEET)
        subprocess.run([os.path.join(TOOLCHAIN, "truss"), "lock", "--offline", "."], cwd=rundir,
                       check=True, capture_output=True)
        return TRUSS.format(sig=truss_sig(sig))
    with open(os.path.join(rundir, "bank.py"), "w") as f:
        f.write(f"# TODO: implement\n# {py_sig(sig)}\n")
    return PYTHON.format(sig=py_sig(sig))


def main():
    task, lang, model, run = sys.argv[1:5]
    run_id = f"{task}__{lang}__{model}__r{run}"
    rundir = os.path.join(WORK, run_id)
    if os.path.exists(rundir):
        shutil.rmtree(rundir)
    os.makedirs(LOGS, exist_ok=True)
    prompt = setup(task, lang, rundir)
    cmd = ["timeout", "-k", "15", str(TIMEOUT), "claude", "-p", prompt, "--model", model, "--max-turns", str(MAX_TURNS),
           "--dangerously-skip-permissions", "--strict-mcp-config", "--setting-sources", "project",
           "--disallowedTools", "WebFetch", "WebSearch", "Agent", "Task",
           "--no-session-persistence", "--output-format", "stream-json", "--verbose"]
    log_path = os.path.join(LOGS, run_id + ".jsonl")
    t0 = time.time()
    timed_out = False
    with open(log_path, "w") as log:
        try:
            env = dict(os.environ, PATH=TOOLCHAIN + os.pathsep + os.environ["PATH"])
            p = subprocess.run(cmd, cwd=rundir, stdout=log, stderr=subprocess.STDOUT, env=env,
                               timeout=TIMEOUT + 60)
            rc = p.returncode
            timed_out = rc in (124, 137)
        except subprocess.TimeoutExpired:
            rc, timed_out = -9, True
    wall = time.time() - t0
    final = {}
    for line in open(log_path):
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if ev.get("type") == "result":
            final = ev
    usage = final.get("usage", {})
    rec = {
        "run_id": run_id, "task": task, "lang": lang, "model": model, "run": int(run),
        "rc": rc, "timed_out": timed_out, "wall_s": round(wall, 1),
        "num_turns": final.get("num_turns"), "subtype": final.get("subtype"),
        "is_error": final.get("is_error"),
        "input_tokens": usage.get("input_tokens"), "output_tokens": usage.get("output_tokens"),
        "cache_read_tokens": usage.get("cache_read_input_tokens"),
        "cache_write_tokens": usage.get("cache_creation_input_tokens"),
        "cost_usd_list": final.get("total_cost_usd"),
        "result_text": (final.get("result") or "")[:400],
    }
    art = os.path.join(ROOT, "results", "artifacts", run_id)
    if os.path.exists(art):
        shutil.rmtree(art)
    os.makedirs(art)
    for name in os.listdir(rundir):
        if name.endswith((".truss", ".py")) and os.path.isfile(os.path.join(rundir, name)):
            shutil.copy(os.path.join(rundir, name), art)
    if "hit your" in rec["result_text"].lower() and "limit" in rec["result_text"].lower():
        # Account usage limit, not an agent outcome: keep out of the results.
        shutil.rmtree(art)
        with open(os.path.join(ROOT, "results", "invalid_usage_limit.jsonl"), "a") as f:
            f.write(json.dumps(rec) + "\n")
        print("USAGE LIMIT " + json.dumps(rec))
        return
    with open(os.path.join(ROOT, "results", "runs.jsonl"), "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(json.dumps(rec))


if __name__ == "__main__":
    main()
