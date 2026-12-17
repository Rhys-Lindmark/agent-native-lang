"""Mutation analysis: how many injected bugs does each toolchain catch, and when?

Takes solutions that pass every hidden test, injects small semantic bugs
(flip a comparison, off-by-one, swap and/or, change a small constant, swap
+/-), and runs each mutant through the same pipeline as the agents:

  static   rejected by the toolchain before running (types, borrow check,
           contracts for Vow)
  examples caught by the visible examples (what an agent sees while working)
  hidden   only caught by the hidden tests (a bug that would ship)
  equiv    passes hidden tests too (likely equivalent; excluded from rates)

Usage: python3 eval/mutate.py <runs-dir>... [--max-per-solution 25] [--out file]
"""
from __future__ import annotations

import argparse
import json
import random
import re
import shutil
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from grade import grade  # noqa: E402
from langs import EXT, build, normalize, run_case, static_check  # noqa: E402

OPS = [
    (r"<=", ["<", ">="]), (r">=", [">", "<="]), (r"(?<![<>=!-])<(?![<=])", ["<=", ">"]),
    (r"(?<![<>=!-])>(?![>=])", [">=", "<"]), (r"==", ["!="]), (r"!=", ["=="]),
    (r"\+ 1\b", ["- 1", ""]), (r"- 1\b", ["+ 1", ""]), (r"\b0\b", ["1"]), (r"\b1\b", ["0", "2"]),
    (r"&&", ["||"]), (r"\|\|", ["&&"]), (r"\band\b", ["or"]), (r"\bor\b", ["and"]),
    (r"(?<=\s)\+(?=\s)", ["-"]), (r"(?<=\s)-(?=\s)", ["+"]), (r"\bmax\b", ["min"]), (r"\bmin\b", ["max"]),
]


def strip_mask(src: str, lang: str) -> list[bool]:
    """True for characters inside string literals or comments (never mutated)."""
    mask = [False] * len(src)
    pat = {
        "py": r"#[^\n]*|\"\"\"[\s\S]*?\"\"\"|'''[\s\S]*?'''|\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'",
        "ts": r"//[^\n]*|/\*[\s\S]*?\*/|`(?:\\.|[^`\\])*`|\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'",
        "rs": r"//[^\n]*|/\*[\s\S]*?\*/|\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\\n])'",
        "vow": r"//[^\n]*|\"(?:\\.|[^\"\\])*\"",
    }[{"pyt": "py", "vowt": "vow"}.get(lang, lang)]
    for m in re.finditer(pat, src):
        for i in range(m.start(), m.end()):
            mask[i] = True
    # never mutate import/use lines or Rust generics/arrows/lifetimes
    for m in re.finditer(r"^\s*(import|use|from)\b[^\n]*", src, re.M):
        for i in range(m.start(), m.end()):
            mask[i] = True
    # never mutate the solution's own tests or contracts: a mutated test that fails is not a
    # caught bug. Vow: example/law items and requires/ensures clauses; pyt: def selftest().
    if lang in ("vow", "vowt"):
        for m in re.finditer(r"^(example|law)\b[\s\S]*?(?=^(?!\s|=>|requires)\S|\Z)", src, re.M):
            for i in range(m.start(), m.end()):
                mask[i] = True
        for m in re.finditer(r"^\s+(requires|ensures)\b[^\n]*", src, re.M):
            for i in range(m.start(), m.end()):
                mask[i] = True
    if lang == "pyt":
        for m in re.finditer(r"^def selftest\b[\s\S]*?(?=^\S|\Z)", src, re.M):
            for i in range(m.start(), m.end()):
                mask[i] = True
    for m in re.finditer(r"->|=>|::<", src):
        for i in range(m.start(), m.end()):
            mask[i] = True
    # generic brackets: `Ident<` with no space before `<`, up to the matching `>`
    if lang in ("rs", "ts"):
        for m in re.finditer(r"[A-Za-z0-9_]<", src):
            start = m.end() - 1
            depth, j = 0, start
            while j < len(src):
                if src.startswith("->", j) or src.startswith("=>", j):
                    j += 2
                    continue
                if src[j] == "<":
                    depth += 1
                elif src[j] == ">":
                    depth -= 1
                    if depth == 0:
                        break
                elif src[j] in ";{\n" or (src[j] == "=" and depth == 1 and not src.startswith("==", j)):
                    j = -1
                    break
                j += 1
            if j > start:
                for i in range(start, j + 1):
                    mask[i] = True
    return mask


def mutants(src: str, lang: str) -> list[tuple[str, str]]:
    mask = strip_mask(src, lang)
    out = []
    for pat, reps in OPS:
        for m in re.finditer(pat, src):
            if any(mask[m.start():m.end()]):
                continue
            for rep in reps:
                line = src.count("\n", 0, m.start()) + 1
                out.append((f"L{line}: {m.group(0)!r} -> {rep!r}", src[:m.start()] + rep + src[m.end():]))
    return out


def classify(lang: str, task: str, mutant_src: str, visible: list, hidden: list) -> str:
    with tempfile.TemporaryDirectory(dir=str(HERE / "runs")) as td:
        d = Path(td)
        src = d / f"solution.{EXT[lang]}"
        src.write_text(mutant_src)
        st = static_check(lang, src, d / "b")
        if not st.ok or not build(lang, src, d / "b")[0]:
            return "static"
        for c in visible:
            ok, out, _ = run_case(lang, src, d / "b", c["input"])
            if not ok or normalize(out) != normalize(c["output"]):
                return "examples"
        for c in hidden:
            ok, out, _ = run_case(lang, src, d / "b", c["input"])
            if not ok or normalize(out) != normalize(c["output"]):
                return "hidden"
        return "equiv"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--max-per-solution", type=int, default=25)
    ap.add_argument("--out", default=str(HERE / "results" / "mutation.jsonl"))
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--per-cell", type=int, default=3, help="max passing solutions per (task, lang)")
    ap.add_argument("--langs", default="", help="comma list of languages to include (default all)")
    a = ap.parse_args()
    sols = []
    for d in a.dirs:
        for ws in sorted(Path(d).iterdir()):
            if not (ws / "meta.json").exists():
                continue
            meta = json.loads((ws / "meta.json").read_text())
            if a.langs and meta["lang"] not in a.langs.split(","):
                continue
            src = ws / f"solution.{EXT[meta['lang']]}"
            if not src.exists():
                continue
            g = grade(ws)
            if g["hidden_passed"] == g["hidden_total"] and \
                    sum(1 for x in sols if x[1] == meta["task"] and x[2] == meta["lang"]) < a.per_cell:
                sols.append((ws, meta["task"], meta["lang"], src.read_text()))
    print(f"{len(sols)} fully passing solutions", flush=True)
    jobs = []
    for ws, task, lang, src in sols:
        ms = mutants(src, lang)
        random.Random(str(ws)).shuffle(ms)
        vis = json.loads((HERE / "cases" / task / "visible.json").read_text())
        hid = json.loads((HERE / "cases" / task / "hidden.json").read_text())
        for desc, msrc in ms[:a.max_per_solution]:
            jobs.append((str(ws), task, lang, desc, msrc, vis, hid))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(a.workers) as ex, open(a.out, "a") as f:
        for (ws, task, lang, desc, *_), res in zip(jobs, ex.map(lambda j: classify(j[2], j[1], j[4], j[5], j[6]), jobs)):
            f.write(json.dumps({"ws": ws, "task": task, "lang": lang, "mutation": desc, "caught_by": res}) + "\n")
    print(f"wrote {len(jobs)} mutants to {a.out}")


if __name__ == "__main__":
    main()
