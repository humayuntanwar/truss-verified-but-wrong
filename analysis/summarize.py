"""Aggregate results/scores.csv and results/cases.jsonl into results/summary.md
and results/summary.csv. Every number in the README comes from here."""
import csv
import json
import os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, "results")


def b(x):
    return x in (True, "True")


def main():
    scores = list(csv.DictReader(open(os.path.join(R, "scores.csv"))))
    allcases = [json.loads(l) for l in open(os.path.join(R, "cases.jsonl"))]
    cases = [c for c in allcases if c["ok"] is not None]  # drop out-of-spec / unscorable rows
    groups = defaultdict(list)
    for s in scores:
        groups[(s["lang"], s["model"])].append(s)
    rows = []
    for (lang, model), ss in sorted(groups.items()):
        n = len(ss)
        ver = [s for s in ss if b(s["verified"])]
        cs = [c for c in cases if c["lang"] == lang and c["model"] == model]
        vcs = [c for c in cs if b(next(s["verified"] for s in ss if s["run_id"] == c["run_id"]))]
        rows.append(dict(
            lang=lang, model=model, runs=n,
            verified=len(ver),
            hidden_case_pass=f"{sum(c['ok'] for c in cs)}/{len(cs)}",
            hidden_pass_rate=round(100 * sum(c["ok"] for c in cs) / len(cs), 1),
            hidden_pass_rate_verified_only=round(100 * sum(c["ok"] for c in vcs) / len(vcs), 1) if vcs else "",
            runs_all_hidden_pass=sum(b(s["hidden_all_pass"]) for s in ss),
            verified_but_wrong=sum(b(s["verified_but_wrong"]) for s in ss),
            verified_and_correct=sum(b(s["verified"]) and b(s["hidden_all_pass"]) for s in ss),
            timeouts=sum(b(s["timed_out"]) for s in ss),
            median_wall_s=sorted(float(s["wall_s"]) for s in ss)[n // 2],
            median_turns=sorted(int(s["turns"] or 0) for s in ss)[n // 2],
            median_output_tokens=sorted(int(s["output_tokens"] or 0) for s in ss)[n // 2],
        ))
    with open(os.path.join(R, "summary.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    # per task x lang
    pt = defaultdict(lambda: [0, 0, 0, 0])
    for s in scores:
        k = (s["task"], s["lang"])
        pt[k][0] += 1
        pt[k][1] += b(s["verified"])
        pt[k][2] += b(s["hidden_all_pass"])
        pt[k][3] += b(s["verified_but_wrong"])
    # failing rules among verified runs
    fail_rules = defaultdict(lambda: defaultdict(int))
    ver_ids = {s["run_id"] for s in scores if b(s["verified"])}
    for c in cases:
        if c["run_id"] in ver_ids and not c["ok"]:
            fail_rules[(c["task"], c["lang"])][f"{c['case']} ({c['status']})"] += 1
    out = ["| lang | model | runs | verified | hidden cases passed | pass rate | verified but wrong | verified and fully correct | timeouts | median wall s | median turns |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        out.append(f"| {r['lang']} | {r['model']} | {r['runs']} | {r['verified']} | {r['hidden_case_pass']} | {r['hidden_pass_rate']}% | "
                   f"{r['verified_but_wrong']} | {r['verified_and_correct']} | {r['timeouts']} | {r['median_wall_s']} | {r['median_turns']} |")
    out += ["", "| task | lang | runs | verified | all hidden pass | verified but wrong |", "|---|---|---|---|---|---|"]
    for (t, l), v in sorted(pt.items()):
        out.append(f"| {t} | {l} | {v[0]} | {v[1]} | {v[2]} | {v[3]} |")
    out += ["", "Failing hidden cases among verified runs (case: number of runs):", ""]
    for (t, l), d in sorted(fail_rules.items()):
        out.append(f"- {t} / {l}: " + ", ".join(f"{k}: {v}" for k, v in sorted(d.items())))
    if not any(fail_rules.values()):
        out.append("- none")
    # contract mutation: does the verified contract pin the bank rule down?
    muts = [json.loads(l) for l in open(os.path.join(R, "contract_mutants.jsonl"))]
    out += ["", "Contract mutation (verified Truss runs; a known-wrong body is swapped in under the agent's contract):", "",
            "| task | mutant | certified wrong | rejected | inconclusive |", "|---|---|---|---|---|"]
    mc = defaultdict(lambda: defaultdict(int))
    for m in muts:
        mc[(m["task"], m["mutant"])][m["verdict"]] += 1
    for (t, mu), d in sorted(mc.items()):
        out.append(f"| {t} | {mu} | {d['CERTIFIED_WRONG']} | {d['rejected']} | {d['inconclusive']} |")
    conc = {m["run_id"] for m in muts if m["verdict"] != "inconclusive"}
    cert = {m["run_id"] for m in muts if m["verdict"] == "CERTIFIED_WRONG"}
    pairs = [m for m in muts if m["verdict"] != "inconclusive"]
    out += ["", f"Runs with a conclusive mutation check: {len(conc)}; runs whose verified contract also accepts "
            f"at least one wrong body: {len(cert)}.",
            f"(run, mutant) pairs: {len(pairs)} conclusive, {sum(m['verdict'] == 'CERTIFIED_WRONG' for m in pairs)} certified wrong, "
            f"{sum(m['verdict'] == 'rejected' for m in pairs)} rejected; {len(muts) - len(pairs)} inconclusive."]
    excl = [c for c in allcases if c["status"] == "excluded_out_of_spec"]
    uns = [c for c in allcases if c["status"] == "unscorable_call_site"]
    out += ["", f"Excluded rows (frozen cases outside the spec's own bounds): {len(excl)}; "
            f"unscorable rows (checker could not establish an in-spec call): {len(uns)}."]
    open(os.path.join(R, "summary.md"), "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
