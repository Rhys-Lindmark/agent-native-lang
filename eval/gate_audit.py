"""Was a failed check gate a real catch or a false alarm?

For one-shot rows whose first attempt failed the static gate because of the
solution's OWN checks (pyt: selftest asserts; vow: examples E500, laws E501/E503,
contracts E504, refines E502), run the first attempt's program on the hidden
tests with those checks skipped. If it passes everything the gate was a false
alarm (the agent's test was wrong); otherwise it caught a real bug.

Usage: python3 eval/gate_audit.py <run-dir> <lang>
"""
from __future__ import annotations

import ast
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from langs import EXT, normalize, run_case, static_check  # noqa: E402

ROOT = HERE.parent


def own_check_failure(lang: str, src: Path, bd: Path) -> str | None:
    st = static_check(lang, src, bd)
    if st.ok:
        return None
    d = st.diagnostics
    if lang == "pyt":
        # compile errors are not the agent's own checks
        r = subprocess.run(["python3", "-m", "py_compile", str(src)], capture_output=True)
        return None if r.returncode else "selftest"
    m = re.search(r"error\[(E5\d\d)\]", d)  # vow / vowt
    return m.group(1) if m else None


def run_skipping_checks(lang: str, src: Path, bd: Path, hidden: list) -> tuple[int, int]:
    if lang == "pyt":
        # Strip every call to selftest() (some files call it under __main__), so a
        # wrong assert can't crash the run. Found by the Phase 1 red-team.
        exe_lang = "py"
        tree = ast.parse(src.read_text())

        class Strip(ast.NodeTransformer):
            def visit_Expr(self, node):
                c = node.value
                if isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id == "selftest":
                    return ast.Pass()
                return node

        stripped = bd / "nochecks.py"
        stripped.write_text(ast.unparse(ast.fix_missing_locations(Strip().visit(tree))))
        src = stripped
    else:
        # contracts compile to runtime checks; drop them too, so a wrong ensures can't crash the run
        # build without running examples/laws: `vow build` only type-checks and emits JS
        exe_lang = "vow"
        r = subprocess.run(["deno", "run", "--quiet", "--allow-read", "--allow-write", str(ROOT / "vow/vow.ts"),
                            "build", str(src), "-o", str(bd / "prog.js"), "--no-contracts"], capture_output=True, text=True)
        if r.returncode:
            return (0, len(hidden))
    ok = 0
    for c in hidden:
        good, out, _ = run_case(exe_lang, src, bd, c["input"])
        ok += good and normalize(out) == normalize(c["output"])
    return ok, len(hidden)


def main() -> None:
    run, lang = Path(sys.argv[1]), sys.argv[2]
    rows = [json.loads(l) for l in (run / "results.jsonl").read_text().splitlines() if l.strip()]
    tally = {"false_alarm": 0, "real_catch": 0}
    detail = []
    for r in rows:
        if r["lang"] != lang or r["attempt1"]["static_ok"]:
            continue
        ws = run / f"{r['task']}-{lang}-{r['sample']}"
        src = ws / f"attempt1.{EXT[lang]}"
        with tempfile.TemporaryDirectory(dir=str(HERE / "runs")) as td:
            bd = Path(td)
            why = own_check_failure(lang, src, bd)
            if not why:
                continue
            hidden = json.loads((ROOT / "eval/cases" / r["task"] / "hidden.json").read_text())
            k, n = run_skipping_checks(lang, src, bd, hidden)
        kind = "false_alarm" if k == n else "real_catch"
        tally[kind] += 1
        detail.append({"task": r["task"], "sample": r["sample"], "gate": why, "hidden_without_gate": f"{k}/{n}",
                       "kind": kind, "repaired": bool(r.get("attempt2")) and
                       r["attempt2"]["hidden_passed"] == r["attempt2"]["hidden_total"]})
    for d in detail:
        print(json.dumps(d))
    print(json.dumps({"lang": lang, **tally}))


if __name__ == "__main__":
    main()
