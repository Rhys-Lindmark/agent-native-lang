"""Grade workspaces against hidden cases. Usage: python3 eval/grade.py <ws>..."""
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from langs import EXT, build, normalize, run_case, static_check  # noqa: E402


def grade(ws: Path, src: Path | None = None) -> dict:
    meta = json.loads((ws / "meta.json").read_text())
    lang, task = meta["lang"], meta["task"]
    src = src or ws / f"solution.{EXT[lang]}"
    hidden = json.loads((HERE / "cases" / task / "hidden.json").read_text())
    res = {"task": task, "lang": lang, "exists": src.exists(), "static_ok": False, "hidden_passed": 0,
           "hidden_total": len(hidden), "fails": []}
    if not src.exists():
        return res
    bdir = ws / ".grade_build"
    st = static_check(lang, src, bdir)
    res["static_ok"] = st.ok
    if not st.ok or not build(lang, src, bdir)[0]:
        return res
    for i, c in enumerate(hidden):
        exited, out, err = run_case(lang, src, bdir, c["input"])
        if exited and normalize(out) == normalize(c["output"]):
            res["hidden_passed"] += 1
        else:
            res["fails"].append(i)
    return res


if __name__ == "__main__":
    for w in sys.argv[1:]:
        r = grade(Path(w))
        print(json.dumps({k: v for k, v in r.items()}))
