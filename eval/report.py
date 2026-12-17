"""Regenerate every results table from the raw run files.

    python3 eval/report.py > eval/results/summary.md

Nothing here is hand-entered: each number comes from eval/runs/*/results.jsonl,
eval/runs/agent-*/ (graded again here), eval/results/mutation-*.jsonl and
eval/results/gate-audit-*.jsonl.
"""
from __future__ import annotations

import collections
import json
import re
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from analyze import wilson  # noqa: E402

SETS = {
    "dev": ["intervals", "ledger", "lru", "toposort", "calc", "rle", "bigsum", "wordfreq"],
    "hard": ["jsonfmt", "dates", "stackvm"],
    "held-out 1": ["inventory", "roman", "csvsum"],
    "held-out 2": ["semver", "wrap", "paths"],
}
TASKSET = {t: s for s, ts in SETS.items() for t in ts}


def load(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]


def full(a: dict | None) -> bool:
    return bool(a) and a["hidden_passed"] == a["hidden_total"]


def pct(k: int, n: int) -> str:
    if n == 0:
        return "-"
    lo, hi = wilson(k, n)
    return f"{k}/{n} ({100*k/n:.0f}%, {100*lo:.0f}-{100*hi:.0f})"


def oneshot_rows() -> dict[str, list[dict]]:
    runs = HERE / "runs"
    out: dict[str, list[dict]] = collections.defaultdict(list)
    for r in load(runs / "oneshot-deepseek" / "results.jsonl"):
        out["vow v0" if r["lang"] == "vow" else r["lang"]].append(r)
    for r in load(runs / "oneshot-deepseek-vow01" / "results.jsonl"):
        out["vow v0.1"].append(r)
    for r in load(runs / "oneshot-deepseek-vow02" / "results.jsonl"):
        out["vow v0.2"].append(r)
    for r in load(runs / "oneshot-deepseek-pyt" / "results.jsonl"):
        out["py+asserts"].append(r)
    for r in load(runs / "oneshot-deepseek-vowt" / "results.jsonl"):
        out["vow v0.2+laws"].append(r)
    return out


def section_oneshot() -> None:
    rows = oneshot_rows()
    order = ["py", "ts", "rs", "py+asserts", "vow v0", "vow v0.1", "vow v0.2", "vow v0.2+laws"]
    print("## 1. DeepSeek V4.1 Flash, one shot plus one repair (n = 10 samples per task)\n")
    print("Cells: full hidden-test passes / samples (percent, 95% Wilson interval).\n")
    for metric, fn in [("First try", lambda r: full(r["attempt1"])),
                       ("After one repair", lambda r: full(r.get("attempt2")))]:
        print(f"### {metric}\n")
        print("| language | " + " | ".join(SETS) + " | all |")
        print("|---|" + "---|" * (len(SETS) + 1))
        for lang in order:
            rs = rows.get(lang, [])
            if not rs:
                continue
            cells = []
            for s in SETS:
                sub = [r for r in rs if TASKSET.get(r["task"]) == s]
                cells.append(pct(sum(fn(r) for r in sub), len(sub)))
            cells.append(pct(sum(fn(r) for r in rs), len(rs)))
            print(f"| {lang} | " + " | ".join(cells) + " |")
        print()
    print("### Failure kinds and cost\n")
    print("| language | n | static fail at first try | passed examples but failed hidden (silent wrong) | "
          "silent wrong / runs that passed every check | median prompt tokens | median output tokens | spend $ |")
    print("|---|---|---|---|---|---|---|---|")
    for lang in order:
        rs = rows.get(lang, [])
        if not rs:
            continue
        static = sum(not r["attempt1"]["static_ok"] for r in rs)
        silent = sum(1 for r in rs if r.get("visible1") and not full(r["attempt1"]))
        passed_checks = sum(1 for r in rs if r.get("visible1"))
        pt = statistics.median(u[0]["prompt_tokens"] for u in [r["usage"] for r in rs] if u)
        ot = statistics.median(u[0]["completion_tokens"] for u in [r["usage"] for r in rs] if u)
        cost = sum(u.get("cost", 0) for r in rs for u in r["usage"])
        print(f"| {lang} | {len(rs)} | {static} | {silent} | {pct(silent, passed_checks)} | {pt:.0f} | {ot:.0f} | {cost:.3f} |")
    print()
    print("### Per task, first try -> after repair (out of 10)\n")
    tasks = [t for s in SETS.values() for t in s]
    print("| task | " + " | ".join(l for l in order if rows.get(l)) + " |")
    print("|---|" + "---|" * len([l for l in order if rows.get(l)]))
    for t in tasks:
        cells = []
        for lang in order:
            rs = rows.get(lang)
            if not rs:
                continue
            sub = [r for r in rs if r["task"] == t]
            cells.append(f"{sum(full(r['attempt1']) for r in sub)}->{sum(full(r.get('attempt2')) for r in sub)}"
                         if sub else "-")
        print(f"| {t} ({TASKSET[t]}) | " + " | ".join(cells) + " |")
    print()


def section_agents() -> None:
    from grade import grade
    print("## 2. Claude agents with the checker as their only compiler (one run per cell)\n")
    print("| model | language | cells | full hidden pass | median checker runs | median tokens | median tool uses |")
    print("|---|---|---|---|---|---|---|")
    for model in ["sonnet", "haiku"]:
        d = HERE / "runs" / f"agent-{model}"
        usage = {u["cell"]: u for u in load(d / "usage.jsonl")}
        by = collections.defaultdict(list)
        for ws in sorted(p for p in d.iterdir() if p.is_dir()):
            if not (ws / "meta.json").exists() or ws.name not in usage:
                continue  # set up but never run
            lang = ws.name.rsplit("-", 1)[1]
            sol = list(ws.glob("solution.*"))
            g = grade(ws) if sol else {"hidden_passed": 0, "hidden_total": 1}
            checks = len(load(ws / "check_log.jsonl"))
            by[lang].append((g, checks, usage.get(ws.name)))
        for lang in ["py", "ts", "rs", "vow"]:
            xs = by.get(lang, [])
            if not xs:
                continue
            ok = sum(full(g) for g, _, _ in xs)
            toks = [u["tokens"] for _, _, u in xs if u]
            tools = [u["tool_uses"] for _, _, u in xs if u]
            print(f"| {model} | {lang} | {len(xs)} | {ok}/{len(xs)} | {statistics.median(c for _, c, _ in xs):.0f} | "
                  f"{statistics.median(toks):.0f} | {statistics.median(tools):.0f} |")
    print()


BASE_LANGS = ["py", "ts", "rs", "pyt", "vow"]  # the common-task set is fixed by these, so new files can't shift it


def has_checks(ws: str) -> bool:
    """Does a Vow solution contain at least one example or law?"""
    for f in Path(ws).glob("solution.vow"):
        return bool(re.search(r"^(example|law)\b", f.read_text(), re.M))
    return False


def mutation_cells() -> tuple[dict, list[str]]:
    rows = []
    for p in ["mutation-baseline-v2.jsonl", "mutation-vow.jsonl", "mutation-pyt.jsonl", "mutation-vowt.jsonl"]:
        rows += load(HERE / "results" / p)
    rows = [r for r in rows if r["caught_by"] != "equiv"]
    cell = collections.defaultdict(collections.Counter)
    for r in rows:
        lang = r["lang"]
        if lang == "vow":
            lang = "vow+checks" if has_checks(r["ws"]) else "vow-nochecks"
        cell[(r["task"], lang)][r["caught_by"]] += 1
        if r["lang"] == "vow":
            cell[(r["task"], "vow")][r["caught_by"]] += 1
    tasks = sorted({t for t, _ in cell})
    common = [t for t in tasks if all((t, l) in cell for l in BASE_LANGS)]
    return cell, common


MLABEL = {"pyt": "py+asserts", "vow": "vow, all (v0, v0.1, agents)", "vow+checks": "  vow with examples or laws",
          "vow-nochecks": "  vow with none", "vowt": "vow v0.2+laws"}


def mutation_table(cell, tasks, langs) -> None:
    print("| language | solutions' bugs | caught before examples run (compiler or own tests) | caught by visible examples | ships (only hidden tests catch it) |")
    print("|---|---|---|---|---|")
    for l in langs:
        c = collections.Counter()
        for t in tasks:
            c += cell.get((t, l), collections.Counter())
        n = sum(c.values())
        if not n:
            continue
        print(f"| {MLABEL.get(l, l)} | {n} | {100*c['static']/n:.1f}% | {100*c['examples']/n:.1f}% | {pct(c['hidden'], n)} |")
    print()


def section_mutation() -> None:
    print("## 3. Injected bugs: where each toolchain catches them\n")
    print("Mutants of solutions that pass every hidden test (up to 3 solutions per task and language, up to 15 mutants "
          "each); equivalent mutants (pass everything) excluded. Mutants never touch the solution's own tests or "
          "contracts. Intervals treat mutants as independent, but they cluster within about 33 solutions per language, "
          "so differences of a few points are not meaningful. The 2% for py+asserts is conditional on asserts that were "
          "already right: only solutions passing their own asserts and every hidden test are mutated.\n")
    cell, common = mutation_cells()
    print(f"### 3a. Tasks every base language has ({len(common)}): {', '.join(common)}\n")
    mutation_table(cell, common, BASE_LANGS + ["vow+checks", "vow-nochecks"])
    vt = [t for t in common if (t, "vowt") in cell]
    if vt:
        print(f"### 3b. Vow v0.2 asked for examples and laws, on the {len(vt)} of those tasks where it has passing solutions: "
              f"{', '.join(vt)}\n")
        mutation_table(cell, vt, ["py", "pyt", "vowt"])
    paired = load(HERE / "results" / "mutation-pyt-paired.jsonl")
    if paired:
        keep = [r for r in paired if r["rerun"] != "equiv" and r["noselftest"] != "equiv"]
        a = sum(r["rerun"] == "hidden" for r in keep)
        b = sum(r["noselftest"] == "hidden" for r in keep)
        print("### 3c. Paired: the same py+asserts mutants with every selftest() call removed (eval/ablate_selftest.py)\n")
        print("| gate | bugs | ships |\n|---|---|---|")
        print(f"| with the model's asserts | {len(keep)} | {pct(a, len(keep))} |")
        print(f"| same code, asserts removed | {len(keep)} | {pct(b, len(keep))} |\n")


def section_gates() -> None:
    print("## 4. When the agent's own checks fail the first attempt: real bug or wrong test?\n")
    print("| run | own-check failures | real bug caught | false alarm (code was right, test was wrong) |")
    print("|---|---|---|---|")
    for name, label in [("gate-audit-pyt.jsonl", "py+asserts"), ("gate-audit-vow0.jsonl", "vow v0 (contracts not stripped)"),
                        ("gate-audit-vow01.jsonl", "vow v0.1 (contracts not stripped)"), ("gate-audit-vow02.jsonl", "vow v0.2"),
                        ("gate-audit-vowt.jsonl", "vow v0.2+laws")]:
        rs = load(HERE / "results" / name)
        if not rs:
            continue
        tot = rs[-1]
        n = tot["false_alarm"] + tot["real_catch"]
        print(f"| {label} | {n} | {tot['real_catch']} | {tot['false_alarm']} |")
    print()


if __name__ == "__main__":
    print("# Results (generated by eval/report.py)\n")
    section_oneshot()
    section_agents()
    section_mutation()
    section_gates()
