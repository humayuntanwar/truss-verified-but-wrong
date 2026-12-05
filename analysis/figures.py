"""Render the two images from results/. Usage: python3 analysis/figures.py OUTDIR"""
import csv
import json
import os
import re
import sys
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, "results")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "images")
os.makedirs(OUT, exist_ok=True)

INK, INK2, MUTED, GRID = "#1f1f1e", "#52514e", "#8a8984", "#e4e3df"
TRUSS, PY = "#2a78d6", "#eb6834"  # categorical slots 1 and 2
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.edgecolor": GRID})


def b(x):
    return x in (True, "True")


def chart():
    scores = list(csv.DictReader(open(os.path.join(R, "scores.csv"))))
    cases = [c for c in (json.loads(l) for l in open(os.path.join(R, "cases.jsonl"))) if c["ok"] is not None]
    muts = [json.loads(l) for l in open(os.path.join(R, "contract_mutants.jsonl"))]
    cells = [("truss", "haiku"), ("truss", "sonnet"), ("python", "haiku"), ("python", "sonnet")]
    labels = [f"{'Truss' if l == 'truss' else 'Python'}\n{m}" for l, m in cells]
    colors = [TRUSS, TRUSS, PY, PY]

    fig, axes = plt.subplots(1, 3, figsize=(15, 5.6), dpi=150)
    fig.patch.set_facecolor("white")

    # panel 1: hidden-rule pass rate (all runs, all cases)
    ax = axes[0]
    vals, ann = [], []
    for l, m in cells:
        cs = [c for c in cases if c["lang"] == l and c["model"] == m]
        p = sum(c["ok"] for c in cs)
        vals.append(100 * p / len(cs))
        ann.append(f"{100 * p / len(cs):.0f}%\n{p}/{len(cs)}")
    bars = ax.bar(range(4), vals, color=colors, width=0.6)
    for bar, a in zip(bars, ann):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 2, a, ha="center", va="bottom", fontsize=10, color=INK)
    ax.set_ylim(0, 118)
    ax.set_title("Hidden bank-rule cases passed\n(all runs, incl. ones that never verified)", fontsize=12, loc="left")

    # panel 2: verified runs, split into fully correct vs verified-but-wrong
    ax = axes[1]
    ok_v, wrong_v, unver = [], [], []
    for l, m in cells:
        ss = [s for s in scores if s["lang"] == l and s["model"] == m]
        ok_v.append(sum(b(s["verified"]) and b(s["hidden_all_pass"]) for s in ss))
        wrong_v.append(sum(b(s["verified_but_wrong"]) for s in ss))
        unver.append(sum(not b(s["verified"]) for s in ss))
    x = range(4)
    ax.bar(x, ok_v, color=colors, width=0.6)
    ax.bar(x, wrong_v, bottom=ok_v, color="white", edgecolor=INK, hatch="///", width=0.6, linewidth=1)
    ax.bar(x, unver, bottom=[a + c for a, c in zip(ok_v, wrong_v)], color=GRID, width=0.6)
    for i in x:
        top = ok_v[i] + wrong_v[i] + unver[i]
        ax.text(i, top + 0.3, f"{ok_v[i]} ok · {wrong_v[i]} wrong\n{unver[i]} not verified", ha="center", va="bottom", fontsize=9)
    ax.set_ylim(0, max(ok_v[i] + wrong_v[i] + unver[i] for i in x) * 1.3)
    ax.set_title("Runs: verified & correct / verified but wrong\n(Truss = proof passes, Python = own tests green)", fontsize=12, loc="left")
    ax.set_ylabel("runs")

    # panel 3: contract mutation (Truss only)
    ax = axes[2]
    tasks = sorted({m["task"] for m in muts})
    cert, tot = [], []
    for t in tasks:
        ms = [m for m in muts if m["task"] == t and m["verdict"] != "inconclusive"]
        runs = {m["run_id"] for m in ms}
        bad_runs = {m["run_id"] for m in ms if m["verdict"] == "CERTIFIED_WRONG"}
        cert.append(len(bad_runs))
        tot.append(len(runs))
    names = [t.split("_", 1)[1].replace("_", " ") for t in tasks]
    y = range(len(tasks))
    ax.barh(y, tot, color=GRID, height=0.6)
    ax.barh(y, cert, color=TRUSS, height=0.6)
    for i in y:
        ax.text(tot[i] + 0.1, i, f"{cert[i]} of {tot[i]}", va="center", fontsize=10)
    ax.set_yticks(list(y), names)
    ax.invert_yaxis()
    ax.set_xlim(0, max(tot) * 1.35 if tot else 1)
    ax.set_title("Verified Truss contracts that also accept\na known-wrong body (wrong body proves too)", fontsize=12, loc="left")
    ax.set_xlabel("verified runs")

    for ax in axes[:2]:
        ax.set_xticks(range(4), labels)
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y" if ax is not axes[2] else "x", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
    fig.suptitle("Agents writing money code: Truss (proved) vs Python (tested), scored on hidden bank rules",
                 fontsize=14, x=0.01, ha="left", fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(os.path.join(OUT, "results_chart.png"), facecolor="white")


def side_by_side(run_id, mutant, spec_line, contract_lines, note, test_labels=None):
    muts = [json.loads(l) for l in open(os.path.join(R, "contract_mutants.jsonl"))]
    m = next(x for x in muts if x["run_id"] == run_id and x["mutant"] == mutant)
    sys.path.insert(0, os.path.join(ROOT, "harness"))
    from mutate_contracts import BODIES
    body = BODIES[m["task"]][mutant].replace(" + 500000) / 1000000", "\n        + 500000) / 1000000")
    fails = []
    for f in m["hidden_failed"][:2]:
        case, rest = f.split(": ", 1)
        label = (test_labels or {}).get(case, "")
        fails.append(f"{case}{chr(10) + '  ' + label if label else ''}\n  {rest}")
    fig = plt.figure(figsize=(16, 7.6), dpi=150)
    fig.patch.set_facecolor("white")
    cols = [
        ("1. The ticket says", spec_line, "DejaVu Sans"),
        (f"2. Agent's contract ({m['model']}), verified", contract_lines, "DejaVu Sans Mono"),
        ("3. Swap in a wrong body:\n    truss check still passes", body, "DejaVu Sans Mono"),
        ("4. Hidden bank tests", "\n\n".join(fails), "DejaVu Sans Mono"),
    ]
    xs = [0.015, 0.25, 0.52, 0.775]
    widths = [0.215, 0.255, 0.24, 0.215]
    for (title, text, font), x, w in zip(cols, xs, widths):
        fig.patches.append(plt.Rectangle((x, 0.13), w, 0.7, transform=fig.transFigure, facecolor="#f7f7f5",
                                         edgecolor=GRID, linewidth=1))
        fig.text(x + 0.008, 0.80, title, fontsize=12.5, fontweight="bold", va="top")
        fig.text(x + 0.008, 0.71, text, fontsize=9.2 if font.endswith("Mono") else 11.5, va="top",
                 family=font, color=INK, linespacing=1.35)
    fig.text(0.015, 0.95, "Verified, but wrong for the bank", fontsize=18, fontweight="bold", va="top")
    fig.text(0.015, 0.895, note, fontsize=11.5, color=INK2, va="top")
    fig.text(0.015, 0.05, f"run {run_id} · mutant '{mutant}' · source: results/contract_mutants.jsonl",
             fontsize=9, color=MUTED)
    fig.savefig(os.path.join(OUT, "verified_but_wrong_case.png"), facecolor="white")


if __name__ == "__main__":
    chart()
    if len(sys.argv) > 2:
        cfg = json.load(open(sys.argv[2]))
        side_by_side(**cfg)
