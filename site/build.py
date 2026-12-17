"""Build site/index.html from site/template.html and the raw results.

    python3 site/build.py

Every number in the charts and the full table comes from eval/ via the same
functions eval/report.py uses. The markdown twin site/index.md is written by hand
(it is the memo, shortened) and checked against these numbers by eye.
"""
from __future__ import annotations

import collections
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "eval"))
from report import SETS, TASKSET, full, load, mutation_cells, oneshot_rows, wilson  # noqa: E402

rows = oneshot_rows()


def rate(lang: str, pred, subset=None) -> tuple[int, int]:
    rs = [r for r in rows.get(lang, []) if subset is None or TASKSET.get(r["task"]) == subset]
    return sum(pred(r) for r in rs), len(rs)


first = lambda r: full(r["attempt1"])  # noqa: E731
repair = lambda r: full(r.get("attempt2"))  # noqa: E731


def ci(k: int, n: int) -> str:
    lo, hi = wilson(k, n)
    return f"{100*lo:.0f}–{100*hi:.0f}%"


# ---- chart 1: bugs that ship (mutation, the fixed set of tasks every base language has)
cell, common = mutation_cells()
# g=1: no model-written tests; g=2: the model's own tests must pass
SHIP = [("py", "Python", 1), ("ts", "TypeScript", 1), ("rs", "Rust", 1), ("vow-nochecks", "Vow, no examples", 1),
        ("pyt", "Python + asserts", 2), ("vow+checks", "Vow with examples", 2), ("vowt", "Vow + examples, laws", 2)]
ship = []
for key, label, g in SHIP:
    c = collections.Counter()
    for t in common:
        c += cell.get((t, key), collections.Counter())
    n = sum(c.values())
    ship.append({"label": label, "g": g, "v": 100 * c["hidden"] / n,
                 "tip": f"{c['hidden']} of {n} injected bugs ship (95% CI {ci(c['hidden'], n)})"})
paired = [r for r in load(ROOT / "eval" / "results" / "mutation-pyt-paired.jsonl")
          if r["rerun"] != "equiv" and r["noselftest"] != "equiv"]
pa = sum(r["rerun"] == "hidden" for r in paired)
pb = sum(r["noselftest"] == "hidden" for r in paired)

# ---- chart 2: first try on held-out set 2
H2 = [("py", "Python", 1), ("ts", "TypeScript", 1), ("rs", "Rust", 1), ("vow v0.1", "Vow v0.1", 1), ("vow v0.2", "Vow v0.2", 1),
      ("py+asserts", "Python + asserts", 2), ("vow v0.2+laws", "Vow v0.2 + laws", 2)]
h2 = []
for key, label, g in H2:
    k, n = rate(key, first, "held-out 2")
    if n:
        h2.append({"label": label, "g": g, "v": 100 * k / n, "tip": f"{k} of {n} runs pass first try (95% CI {ci(k, n)})"})

# ---- full table
order = ["py", "ts", "rs", "py+asserts", "vow v0", "vow v0.1", "vow v0.2", "vow v0.2+laws"]
head = "<thead><tr><th>Language</th>" + "".join(f"<th class=n>First try, {s}</th>" for s in SETS) + \
       "<th class=n>First try, all</th><th class=n>After repair, all</th></tr></thead>"
body = []
for lang in order:
    if not rows.get(lang):
        continue
    cells = []
    for s in SETS:
        k, n = rate(lang, first, s)
        cells.append(f"<td class=n>{k}/{n}</td>" if n else "<td class=n>–</td>")
    k, n = rate(lang, first)
    k2, _ = rate(lang, repair)
    body.append(f"<tr><td>{html.escape(lang)}</td>{''.join(cells)}<td class=n>{k}/{n} ({100*k/n:.0f}%)</td>"
                f"<td class=n>{k2}/{n} ({100*k2/n:.0f}%)</td></tr>")
table = head + "<tbody>" + "".join(body) + "</tbody>"

data = {"ship": ship, "h2": h2, "full": table}
page = (ROOT / "site" / "template.html").read_text()
page = page.replace("DATA_JSON", json.dumps(data))

page = page.replace("PAIRED_A", f"{pa} of {len(paired)}").replace("PAIRED_B", f"{pb} of {len(paired)}")
(ROOT / "site" / "index.html").write_text(page)
print(json.dumps({"ship": [(r["label"], round(r["v"], 1)) for r in ship], "paired": (pa, pb, len(paired)),
                  "h2": [(r["label"], round(r["v"], 1)) for r in h2]}))
