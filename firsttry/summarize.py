"""Merge graded rows into firsttry/results.json (local; reads JSON only).

    python3 firsttry/summarize.py

Per model × language and per language (all models pooled), for all 25 tasks and
for the 21 portable ones (no numbers beyond 64 bits):
  n               programs (task × sample)
  builds          first attempt compiles (interpreted languages: passes a syntax check)
  first_try       first attempt passes every hidden test
  after_feedback  passes every hidden test after at most one round of feedback; the
                  round runs only when the first attempt failed to build or failed a
                  visible example, so a program that passed the examples but failed
                  hidden tests keeps its first-try result
  first_try_last_block  sensitivity: first try with the code taken from the last full
                  code block of the reply instead of the longest (see reextract.py)
  after_stripped  (probe model only) the same, but the feedback only named the kind
                  of failure ("failed to build", "wrong output on an example")
Each rate has a 95% Wilson interval. Intervals treat programs as independent,
but programs for the same task are correlated, so read small gaps with care.
"""
from __future__ import annotations

import collections
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from gen import MODELS, PROBE  # noqa: E402
from langs import CORE, DREADED, NEEDS_BIGINT, TASKS  # noqa: E402


def wilson(k: int, n: int, z: float = 1.96) -> list[float]:
    if n == 0:
        return [0.0, 0.0]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0.0, c - h), 4), round(min(1.0, c + h), 4)]


def rate(k: int, n: int) -> dict:
    return {"k": k, "n": n, "rate": round(k / n, 4) if n else None, "ci95": wilson(k, n)}


def full(r: dict | None) -> bool:
    """Passes the visible examples and every hidden test."""
    return bool(r) and r["visible_pass"] and r["hidden_passed"] == r["hidden_total"]


def main() -> None:
    rows = []
    for f in sorted((HERE / "graded").glob("graded-*.jsonl")):
        rows += [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
    by = collections.defaultdict(dict)
    for r in rows:
        by[(r["model"], r["task"], r["lang"], r["sample"])][r["attempt"]] = r
    progs = []
    for (model, task, lang, sample), atts in by.items():
        a1 = atts.get("attempt1")
        if a1 is None:
            continue
        retried = not a1["visible_pass"]
        p = {"model": model, "task": task, "lang": lang, "sample": sample, "portable": task not in NEEDS_BIGINT,
             "builds": a1["compiled"], "first_try": full(a1),
             "after_feedback": full(a1) or (retried and full(atts.get("attempt2"))),
             "after_stripped": (full(a1) or (retried and full(atts.get("attempt2s")))) if model == PROBE else None,
             "first_try_last_block": full(atts.get("attempt1L", a1)),
             "retried": retried, "feedback_kind": a1.get("feedback_kind")}
        progs.append(p)

    def summarize(ps: list[dict]) -> dict:
        out = {"n": len(ps)}
        for m in ["builds", "first_try", "after_feedback", "first_try_last_block"]:
            out[m] = rate(sum(p[m] for p in ps), len(ps))
        st = [p for p in ps if p["after_stripped"] is not None]
        if st:
            out["after_stripped"] = rate(sum(p["after_stripped"] for p in st), len(st))
        return out

    result = {
        "description": "First-try success by language: cheap open-weight models write each task once; programs are "
                       "built and tested in GitHub Actions. See firsttry/README.md.",
        "repo": "https://github.com/Rhys-Lindmark/agent-native-lang/tree/main/firsttry",
        "models": MODELS, "probe_model": PROBE, "languages": CORE + DREADED, "tasks": TASKS,
        "needs_bigint": sorted(NEEDS_BIGINT), "metrics": __doc__.split("\n\n")[1],
        "by_language": {}, "by_model_language": {},
    }
    for subset, keep in [("all", lambda p: True), ("portable", lambda p: p["portable"])]:
        result["by_language"][subset] = {}
        result["by_model_language"][subset] = {}
        for lang in CORE + DREADED:
            ps = [p for p in progs if p["lang"] == lang and keep(p)]
            if lang in CORE:
                result["by_language"][subset][lang] = summarize(ps)
            for model in MODELS:
                mps = [p for p in ps if p["model"] == model]
                if mps:
                    result["by_model_language"][subset].setdefault(model, {})[lang] = summarize(mps)
    # Pre-registered paired comparisons (firsttry/PREREGISTRATION.md): differences in rate between
    # two arms on the same (model, task, sample) programs, 95% interval from a bootstrap over tasks.
    def paired(ps: list[dict], fa, fb, seed: str) -> dict:
        import random
        per_task = collections.defaultdict(list)
        for x in ps:
            d = fa(x)
            e = fb(x)
            if d is not None and e is not None:
                per_task[x["task"]].append(d - e)
        tasks = sorted(per_task)
        if not tasks:
            return {}
        flat = [v for t in tasks for v in per_task[t]]
        r = random.Random(seed)
        boots = []
        for _ in range(4000):
            sample = [per_task[t] for t in (r.choice(tasks) for _ in tasks)]
            vals = [v for vs in sample for v in vs]
            boots.append(sum(vals) / len(vals))
        boots.sort()
        return {"diff": round(sum(flat) / len(flat), 4), "ci95": [round(boots[99], 4), round(boots[3899], 4)],
                "pairs": len(flat), "tasks": len(tasks)}

    port = [p for p in progs if p["portable"]]
    idx = {(p["model"], p["task"], p["sample"], p["lang"]): p for p in port}

    def lang_vs(a: str, b: str, metric: str = "first_try") -> dict:
        base = [p for p in port if p["lang"] == a]
        return paired(base, lambda x: int(x[metric]),
                      lambda x: int(idx[(x["model"], x["task"], x["sample"], b)][metric])
                      if (x["model"], x["task"], x["sample"], b) in idx else None, f"{a}-{b}-{metric}")

    comps = {f"{a} minus {b}, first try": lang_vs(a, b)
             for a, b in [("python", "rust"), ("typescript", "javascript"), ("cpp", "c"), ("go", "rust"),
                          ("python", "typescript")]}
    for lang in CORE:
        ps = [p for p in port if p["lang"] == lang]
        comps[f"{lang}: feedback gain (after feedback minus first try)"] = paired(
            ps, lambda x: int(x["after_feedback"]), lambda x: int(x["first_try"]), f"gain-{lang}")
        ps = [p for p in ps if p["after_stripped"] is not None]
        comps[f"{lang}: full minus stripped feedback (probe model)"] = paired(
            ps, lambda x: int(x["after_feedback"]), lambda x: int(x["after_stripped"]), f"strip-{lang}")
    result["paired_comparisons_portable"] = comps

    # per-task first-try table for the core languages, pooled over models
    per_task = {}
    for task in TASKS:
        per_task[task] = {}
        for lang in CORE:
            ps = [p for p in progs if p["task"] == task and p["lang"] == lang]
            if ps:
                per_task[task][lang] = [sum(p["first_try"] for p in ps), len(ps)]
    result["first_try_by_task"] = per_task
    (HERE / "results.json").write_text(json.dumps(result, indent=1))
    print(json.dumps({lang: (v["first_try"]["rate"], v["after_feedback"]["rate"])
                      for lang, v in result["by_language"]["all"].items()}))


if __name__ == "__main__":
    main()
