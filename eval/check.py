"""Agent-facing checker: static check + build + visible examples, logged.

Usage (from inside a workspace): python3 <repo>/eval/check.py [workspace]
Reads workspace/meta.json for {task, lang}, checks solution.<ext> against
visible examples only and appends one JSON line per call to check_log.jsonl,
so the harness can recover first-try results and the repair trajectory.
"""
import json, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from langs import EXT, build, normalize, run_case, static_check  # noqa: E402

ws = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
meta = json.loads((ws / "meta.json").read_text())
lang = meta["lang"]
src = ws / f"solution.{EXT[lang]}"
if not src.exists():
    print(f"no {src.name} in {ws}"); sys.exit(2)
cases = json.loads((ws / "examples.json").read_text())
bdir = ws / ".build"
st = static_check(lang, src, bdir)
rec = {"ts": time.time(), "static_ok": st.ok, "static_s": round(st.seconds, 3), "passed": 0,
       "total": len(cases), "src_bytes": src.stat().st_size}
lines = []
if not st.ok:
    lines.append("STATIC CHECK FAILED:\n" + st.diagnostics.strip())
    rec["diag"] = st.diagnostics[-1500:]
else:
    ok, msg = build(lang, src, bdir)
    if not ok:
        lines.append("BUILD FAILED:\n" + msg.strip()); rec["static_ok"] = False; rec["diag"] = msg[-1500:]
    else:
        for i, c in enumerate(cases):
            exited, out, err = run_case(lang, src, bdir, c["input"])
            if exited and normalize(out) == normalize(c["output"]):
                rec["passed"] += 1
            else:
                lines.append(f"example {i+1} FAILED\n--- input ---\n{c['input']}--- expected ---\n{c['output']}"
                             f"--- got ---\n{out}" + (f"--- stderr ---\n{err[-1500:]}" if err.strip() else ""))
with open(ws / "check_log.jsonl", "a") as f:
    f.write(json.dumps(rec) + "\n")
print("\n".join(lines))
print(f"RESULT: static {'ok' if rec['static_ok'] else 'FAILED'}, examples {rec['passed']}/{rec['total']} passed")
sys.exit(0 if rec["static_ok"] and rec["passed"] == rec["total"] else 1)
