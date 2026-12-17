"""Grade every generated program for one language. Runs in GitHub Actions only.

    python3 firsttry/grade.py --lang rust --out graded-rust.jsonl [--tsc path]

For each firsttry/runs/<model>/<task>/<lang>/s<k>/attempt*.<ext>:
  1. build (compile, or syntax check for interpreted languages), 60 s limit;
  2. run the visible examples: the first failure becomes the repair feedback;
  3. run the hidden cases (10 s each; after 2 timeouts the rest count as failed).
Feedback only ever describes visible examples or build errors, never hidden cases.
A case passes when stdout matches; a nonzero exit status is recorded but not
failed (the prompt asks for exit status 0). For interpreted languages a failed
syntax check is recorded as "did not build" but the program still runs.
The smoke programs in firsttry/smoke/ are graded first; if one fails, the
toolchain is broken and the job stops.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from langs import LANGS  # noqa: E402

CASES = ROOT / "eval" / "cases"
RUN_TIMEOUT = 10
BUILD_TIMEOUT = 60
MAX_OUT = 8 * 1024 * 1024


def norm(s: str) -> str:
    return "\n".join(line.rstrip() for line in s.replace("\r\n", "\n").rstrip("\n").split("\n"))


def fill(cmd: list[str], src: Path, bd: Path, tsc: str) -> list[str]:
    # tsc is .../node_modules/.bin/tsc, so the type definitions are in .../node_modules/@types
    types = str(Path(os.path.abspath(tsc)).parents[1] / "@types") if "/" in tsc else "node_modules/@types"  # no resolve(): .bin/tsc is a symlink
    return [c.format(src=str(src), dir=str(bd), bin=str(bd / "prog"), tsc=tsc, types=types) for c in cmd]


VERSION_CMD = {"python": ["python3", "--version"], "go": ["go", "version"], "typescript": ["{tsc}", "--version"],
               "javascript": ["node", "--version"], "rust": ["rustc", "--version"], "c": ["gcc", "-dumpfullversion"],
               "cpp": ["g++", "-dumpfullversion"], "php": ["php", "-r", "echo PHP_VERSION;"],
               "perl": ["perl", "-e", "print $^V"], "dafny": ["dafny", "--version"],
               "lean": ["lean", "--version"]}


def toolchain_version(lang: str, tsc: str) -> str:
    cmd = [c.format(tsc=tsc) for c in VERSION_CMD[lang]]
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=30).stdout.strip()[:80]
    except Exception:  # noqa: BLE001
        return "unknown"


def head_tail(s: str, n: int = 2500) -> str:
    return s if len(s) <= n else s[: n - 600] + "\n[...]\n" + s[-500:]


def run_one(cmd: list[str], inp: str, cwd: Path) -> tuple[str, str, str]:
    """Returns (status, stdout, stderr); status is ok | crash | timeout."""
    try:
        p = subprocess.run(cmd, input=inp.encode(), capture_output=True, timeout=RUN_TIMEOUT, cwd=cwd)
    except subprocess.TimeoutExpired:
        return "timeout", "", ""
    out = p.stdout[:MAX_OUT].decode("utf-8", "replace")
    err = p.stderr[-4000:].decode("utf-8", "replace")
    return ("ok" if p.returncode == 0 else "crash"), out, err


def grade_file(lang: str, src_path: Path, case_dir: Path, tsc: str) -> dict:
    spec = LANGS[lang]
    vis = json.loads((case_dir / "visible.json").read_text())
    hid = json.loads((case_dir / "hidden.json").read_text())
    with tempfile.TemporaryDirectory() as td:
        bd = Path(td)
        src = bd / f"solution.{spec['ext']}"
        shutil.copy(src_path, src)
        rec: dict = {"compiled": False, "visible_pass": False, "hidden_passed": 0, "hidden_total": len(hid)}
        if not src.read_text(errors="replace").strip():
            rec["feedback_kind"] = "build"
            rec["feedback"] = "The reply contained no program."
            return rec
        try:
            b = subprocess.run(fill(spec["build"], src, bd, tsc), capture_output=True, timeout=spec.get("build_timeout", BUILD_TIMEOUT), cwd=bd)
            build_ok = b.returncode == 0
            build_msg = (b.stdout + b.stderr).decode("utf-8", "replace").replace(str(bd) + "/", "")
        except subprocess.TimeoutExpired:
            build_ok, build_msg = False, f"build timed out after {BUILD_TIMEOUT} s"
        if not build_ok and not spec.get("interpreted"):
            rec["feedback_kind"] = "build"
            rec["feedback"] = "The program failed to build:\n" + head_tail(build_msg)
            return rec
        rec["compiled"] = build_ok
        cmd = fill(spec["run"], src, bd, tsc)
        rec["feedback_kind"] = None
        rec["visible_pass"] = True
        for c in vis:
            st, out, err = run_one(cmd, c["input"], bd)
            if st == "timeout" or norm(out) != norm(c["output"]):
                rec["visible_pass"] = False
                what = {"timeout": f"timed out after {RUN_TIMEOUT} s", "crash": "exited with an error"}.get(st, "")
                fb = f"On this example input:\n```\n{c['input']}```\nexpected output:\n```\n{c['output']}```\n"
                if st == "ok" or (st == "crash" and out.strip()):
                    rec["feedback_kind"] = "wrong"
                    fb += f"but the program printed:\n```\n{out[:2000]}\n```\n"
                    if st == "crash" and err:
                        fb += f"and exited with an error; stderr:\n```\n{err[-1500:]}\n```\n"
                else:
                    rec["feedback_kind"] = st
                    fb += f"but the program {what}.\n"
                    if out:
                        fb += f"Its output so far:\n```\n{out[:1000]}\n```\n"
                    if err:
                        fb += f"stderr:\n```\n{err[-1500:]}\n```\n"
                rec["feedback"] = fb
                break
        timeouts = nonzero = 0
        for c in hid:
            if timeouts >= 2:
                break
            st, out, _ = run_one(cmd, c["input"], bd)
            timeouts += st == "timeout"
            nonzero += st == "crash"
            rec["hidden_passed"] += st != "timeout" and norm(out) == norm(c["output"])
        rec["hidden_timeouts"] = timeouts
        rec["hidden_nonzero_exit"] = nonzero
        return rec


def smoke(lang: str, tsc: str) -> None:
    src = HERE / "smoke" / f"solution.{LANGS[lang]['ext']}"
    r = grade_file(lang, src, HERE / "smoke", tsc)
    if not (r["compiled"] and r["visible_pass"] and r["hidden_passed"] == r["hidden_total"]):
        print(f"SMOKE FAILED for {lang}: {json.dumps(r)[:3000]}", file=sys.stderr)
        sys.exit(2)
    print(f"smoke ok: {lang}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--tsc", default="tsc")
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 4)
    a = ap.parse_args()
    smoke(a.lang, a.tsc)
    ext = LANGS[a.lang]["ext"]
    files = sorted((HERE / "runs").glob(f"*/*/{a.lang}/s*/attempt*.{ext}"))
    print(f"{len(files)} programs to grade")
    version = toolchain_version(a.lang, a.tsc)

    def job(f: Path) -> dict:
        model, task, _, sample = f.parts[-5:-1]
        attempt = f.stem  # attempt1 | attempt2 | attempt2s
        r = grade_file(a.lang, f, CASES / task, a.tsc)
        return {"model": model, "task": task, "lang": a.lang, "sample": sample, "attempt": attempt,
                "toolchain": version, **r}

    with ThreadPoolExecutor(a.workers) as ex, open(a.out, "w") as out:
        for i, r in enumerate(ex.map(job, files), 1):
            out.write(json.dumps(r) + "\n")
            if i % 50 == 0:
                print(f"{i}/{len(files)}", flush=True)


if __name__ == "__main__":
    main()
