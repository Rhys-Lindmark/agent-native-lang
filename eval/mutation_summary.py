"""Summarize mutation results on the tasks every language has: python3 eval/mutation_summary.py <jsonl>..."""
import collections
import json
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from analyze import wilson  # noqa: E402

rows = [json.loads(l) for p in sys.argv[1:] for l in open(p) if l.strip()]
rows = [r for r in rows if r["caught_by"] != "equiv"]
cell = collections.defaultdict(collections.Counter)
for r in rows:
    cell[(r["task"], r["lang"])][r["caught_by"]] += 1
langs = sorted({l for _, l in cell})
tasks = sorted({t for t, _ in cell})
common = [t for t in tasks if all((t, l) in cell for l in langs)]
print("tasks common to", langs, ":", common)
for l in langs:
    c = collections.Counter()
    for t in common:
        c += cell[(t, l)]
    n = sum(c.values())
    lo, hi = wilson(c["hidden"], n)
    print(f"{l:4} bugs {n:4}  static {100*c['static']/n:5.1f}%  examples {100*c['examples']/n:5.1f}%  "
          f"ships {100*c['hidden']/n:5.1f}% (95% CI {100*lo:.1f}-{100*hi:.1f})")
