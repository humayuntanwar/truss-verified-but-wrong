"""Run the full grid with a small worker pool. Order is run-major so every
task x lang x model cell gets run 1 before any cell gets run 2.
Usage: python3 harness/batch.py RUNS PARALLEL [first_run]"""
import itertools
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TASKS = sorted(json.load(open(os.path.join(ROOT, "tasks", "signatures.json"))))
STOP = os.path.join(ROOT, "..", "logs", "STOP")


def done_ids():
    p = os.path.join(ROOT, "results", "runs.jsonl")
    if not os.path.exists(p):
        return set()
    return {json.loads(l)["run_id"] for l in open(p)}


def one(job):
    task, lang, model, run = job
    if os.path.exists(STOP):
        return
    rid = f"{task}__{lang}__{model}__r{run}"
    if rid in done_ids():
        return
    p = subprocess.run([sys.executable, os.path.join(ROOT, "harness", "run_agent.py"), task, lang, model, str(run)],
                       capture_output=True, text=True)
    line = (p.stdout.strip().splitlines() or [p.stderr[-300:]])[-1]
    print(line, flush=True)
    low = line.lower()
    if "usage limit" in low or "hit your" in low or "rate limit" in low or "limit reached" in low:
        open(STOP, "w").write(line)


def main():
    runs, par = int(sys.argv[1]), int(sys.argv[2])
    first = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    jobs = [(t, l, m, r) for r in range(first, first + runs)
            for t, l, m in itertools.product(TASKS, ["truss", "python"], ["sonnet", "haiku"])]
    with ThreadPoolExecutor(par) as ex:
        list(ex.map(one, jobs))
    print("BATCH DONE", flush=True)


if __name__ == "__main__":
    main()
