"""Summarize one-shot results: python3 eval/analyze.py <results.jsonl>... [--json out]"""
from __future__ import annotations

import json
import math
import sys
from collections import defaultdict
from pathlib import Path


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0, c - h), min(1, c + h))


def load(paths: list[str]) -> list[dict]:
    rows = []
    for p in paths:
        for line in Path(p).read_text().splitlines():
            if line.strip():
                rows.append(json.loads(line))
    return rows


def full(a: dict | None) -> bool:
    return bool(a) and a["hidden_passed"] == a["hidden_total"]


def summarize(rows: list[dict]) -> dict:
    by = defaultdict(list)
    for r in rows:
        if "attempt1" in r:
            by[r["lang"]].append(r)
    out = {}
    for lang, rs in sorted(by.items()):
        n = len(rs)
        s1 = sum(r["attempt1"]["static_ok"] for r in rs)
        p1 = sum(full(r["attempt1"]) for r in rs)
        p2 = sum(full(r.get("attempt2")) for r in rs)
        failed_static = [r for r in rs if not r["attempt1"]["static_ok"]]
        fixed_static = sum(full(r.get("attempt2")) for r in failed_static)
        vis_fail = [r for r in rs if r["attempt1"]["static_ok"] and not r.get("visible1")]
        fixed_vis = sum(full(r.get("attempt2")) for r in vis_fail)
        silent = sum(1 for r in rs if r.get("visible1") and not full(r["attempt1"]))
        toks = [u["completion_tokens"] for r in rs for u in r["usage"][:1]]
        out[lang] = {
            "n": n, "static_ok_first": s1, "pass_first": p1, "pass_after_repair": p2,
            "pass_first_ci": wilson(p1, n), "pass_after_repair_ci": wilson(p2, n),
            "static_fail_first": len(failed_static), "static_fail_repaired": fixed_static,
            "examples_fail_first": len(vis_fail), "examples_fail_repaired": fixed_vis,
            "silent_wrong": silent,
            "median_output_tokens": sorted(toks)[len(toks) // 2] if toks else None,
        }
        per_task = defaultdict(lambda: [0, 0, 0])
        for r in rs:
            t = per_task[r["task"]]
            t[0] += 1
            t[1] += full(r["attempt1"])
            t[2] += full(r.get("attempt2"))
        out[lang]["per_task"] = {k: {"n": v[0], "first": v[1], "repaired": v[2]} for k, v in sorted(per_task.items())}
    return out


if __name__ == "__main__":
    argv = sys.argv[1:]
    jout = None
    if "--json" in argv:
        i = argv.index("--json"); jout = argv[i + 1]; del argv[i:i + 2]
    args = argv
    s = summarize(load(args))
    for lang, d in s.items():
        print(f"\n== {lang}  n={d['n']}")
        print(f"  first-try full pass  {d['pass_first']}/{d['n']}  CI {d['pass_first_ci'][0]:.2f}-{d['pass_first_ci'][1]:.2f}")
        print(f"  after 1 repair       {d['pass_after_repair']}/{d['n']}")
        print(f"  static fail first    {d['static_fail_first']} (repaired to full pass: {d['static_fail_repaired']})")
        print(f"  examples fail first  {d['examples_fail_first']} (repaired: {d['examples_fail_repaired']})")
        print(f"  silent wrong (passed examples, failed hidden): {d['silent_wrong']}")
        print(f"  median output tokens {d['median_output_tokens']}")
        print("  per task: " + ", ".join(f"{k} {v['first']}/{v['n']}->{v['repaired']}" for k, v in d["per_task"].items()))
    if jout:
        Path(jout).write_text(json.dumps(s, indent=1))
