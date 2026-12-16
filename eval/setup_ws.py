"""Create agent workspaces: python3 eval/setup_ws.py <run_name> <langs> [tasks]"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
run, langs = sys.argv[1], sys.argv[2].split(",")
tasks = sys.argv[3].split(",") if len(sys.argv) > 3 else sorted(p.name for p in (HERE / "cases").iterdir())
for t in tasks:
    for l in langs:
        ws = HERE / "runs" / run / f"{t}-{l}"
        ws.mkdir(parents=True, exist_ok=True)
        (ws / "meta.json").write_text(json.dumps({"task": t, "lang": l}))
        (ws / "examples.json").write_text((HERE / "cases" / t / "visible.json").read_text())
        (ws / "spec.md").write_text((HERE / "cases" / t / "spec.md").read_text())
        print(ws)
