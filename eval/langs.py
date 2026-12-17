"""Per-language toolchain: static check, build, run.

Every language goes through the same three stages so results are comparable:
  static  - what the toolchain rejects without running the program
            (py: byte-compile [+ mypy column reported separately], ts: deno check,
             rs: rustc type/borrow check, vow: the prototype's checker)
  build   - produce something runnable
  run     - feed one test input on stdin, capture stdout
"""
from __future__ import annotations

import os
import shutil
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TIMEOUT = 10
# VOW_HOME points at another Vow checkout (e.g. an older tagged version) for comparisons
VOW = Path(os.environ.get("VOW_HOME", str(ROOT / "vow")))

EXT = {"py": "py", "ts": "ts", "rs": "rs", "vow": "vow", "pyt": "py", "vowt": "vow"}


@dataclass
class Static:
    ok: bool
    diagnostics: str
    seconds: float


def _run(cmd: list[str], cwd: Path | None = None, inp: str | None = None, timeout: int = 120):
    t = time.time()
    try:
        p = subprocess.run(cmd, cwd=cwd, input=inp, capture_output=True, text=True, timeout=timeout,
                           env={**os.environ, "NO_COLOR": "1", "DENO_NO_UPDATE_CHECK": "1"})
        return p.returncode, p.stdout, p.stderr, time.time() - t
    except subprocess.TimeoutExpired:
        return -9, "", f"timeout after {timeout}s", time.time() - t


def static_check(lang: str, src: Path, build_dir: Path) -> Static:
    lang = "vow" if lang == "vowt" else lang  # vowt: Vow, prompted to write examples and laws
    build_dir.mkdir(parents=True, exist_ok=True)
    if lang == "py":
        rc, out, err, s = _run(["python3", "-m", "py_compile", str(src)])
    elif lang == "pyt":
        # ablation: Python plus agent-written assert tests in selftest(), run before the examples
        rc, out, err, s = _run(["python3", "-m", "py_compile", str(src)])
        if rc == 0:
            code = ("import importlib.util,sys\n"
                    f"spec=importlib.util.spec_from_file_location('solution',{str(src.resolve())!r})\n"
                    "m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\n"
                    "f=getattr(m,'selftest',None)\n"
                    "if f is None: sys.exit('no selftest() function defined')\n"
                    "f()\n")
            rc, out2, err2, s2 = _run(["python3", "-I", "-c", code], cwd=src.parent, inp="", timeout=60)
            out, err, s = out + out2, err + err2, s + s2
    elif lang == "ts":
        rc, out, err, s = _run(["deno", "check", "--quiet", str(src)])
    elif lang == "rs":
        exe = build_dir / "prog"
        rc, out, err, s = _run(["rustc", "--edition", "2024", "-C", "opt-level=2",
                                "-C", "overflow-checks=on", "-o", str(exe), str(src)])
    elif lang == "vow":
        rc, out, err, s = _run(["deno", "run", "--quiet", "--allow-read", "--allow-write",
                                str(VOW / "vow.ts"), "check", str(src)])
    else:
        raise ValueError(lang)
    return Static(rc == 0, (out + err)[-4000:], s)


def mypy_check(src: Path) -> Static | None:
    mypy = ROOT / "tools" / "venv" / "bin" / "mypy"
    if not mypy.exists():
        return None
    rc, out, err, s = _run([str(mypy), "--strict", "--no-error-summary", "--cache-dir",
                            "/dev/null", str(src)])
    return Static(rc == 0, (out + err)[-4000:], s)


def run_case(lang: str, src: Path, build_dir: Path, inp: str) -> tuple[bool, str, str]:
    """Return (exited_ok, stdout, stderr)."""
    lang = "vow" if lang == "vowt" else lang  # vowt: Vow, prompted to write examples and laws
    if lang in ("py", "pyt"):
        cmd = ["python3", str(src)]
    elif lang == "ts":
        cmd = ["deno", "run", "--quiet", "--no-prompt", str(src)]
    elif lang == "rs":
        cmd = [str(build_dir / "prog")]
    elif lang == "vow":
        cmd = ["deno", "run", "--quiet", "--no-prompt", "--allow-read", str(build_dir / "prog.js")]
    else:
        raise ValueError(lang)
    rc, out, err, _ = _run(cmd, inp=inp, timeout=TIMEOUT)
    return rc == 0, out, err


def build(lang: str, src: Path, build_dir: Path) -> tuple[bool, str]:
    """Build step after a passing static check (rustc already built the binary)."""
    lang = "vow" if lang == "vowt" else lang  # vowt: Vow, prompted to write examples and laws
    if lang == "vow":
        rc, out, err, _ = _run(["deno", "run", "--quiet", "--allow-read", "--allow-write",
                                str(VOW / "vow.ts"), "build", str(src),
                                "-o", str(build_dir / "prog.js")])
        return rc == 0, out + err
    return True, ""


def normalize(s: str) -> str:
    """Compare outputs ignoring trailing whitespace on lines and at the end."""
    return "\n".join(l.rstrip() for l in s.rstrip().split("\n")) if s.strip() else ""


def tool_available(lang: str) -> bool:
    tool = {"py": "python3", "pyt": "python3", "ts": "deno", "rs": "rustc", "vow": "deno", "vowt": "deno"}[lang]
    return shutil.which(tool) is not None
