"""One-shot + one-repair eval through OpenRouter (cheap open-weight model).

For each (task, language, sample): ask for a full program, check it on the
visible examples with the language's toolchain, and if it fails send the
checker's output back once and ask for a fix. Both attempts are graded on the
hidden cases. This measures (a) first-try pass rate and (b) how often one round
of toolchain feedback repairs the program: a direct test of "error messages an
agent can act on".

Usage: python3 eval/oneshot.py --langs py,ts,rs --samples 5 [--budget 1.00]
Key is read by reference from ~/.config/keys.env (OPENROUTER_API_KEY).
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from grade import grade  # noqa: E402
from langs import EXT  # noqa: E402

# deepseek/deepseek-v4.1-flash-1017: Rhys's default cheap open-weight coding model
# Reasoning is turned off: with it on, the model often spent the whole token budget
# thinking and returned no code (seen 2026-12-16 on calc). (picked 2026-11-22, price re-checked 2026-12-14: $0.04 in / $0.50 out per M tokens).
MODEL = "deepseek/deepseek-v4.1-flash-1017"
PRICE_IN, PRICE_OUT = 0.04e-6, 0.50e-6

LANG_NAME = {"py": "Python 3.12 (standard library only)",
             "ts": "TypeScript run with Deno 2 (`deno check` strict mode, then `deno run`; no npm packages; "
                   "read stdin with `Deno.stdin`)",
             "rs": "Rust (edition 2024, single file compiled with `rustc`, standard library only, no crates)",
             "vow": "Vow (the language described in the reference below)",
             "vowt": "Vow (the language described in the reference below). Also write the task's rules as "
                     "`example` lines (one per rule or edge case, calling your own functions directly) and the "
                     "properties you expect as `law`s. The checker runs every example and law before the visible "
                     "examples, so a failing one shows up as a check failure",
             "pyt": "Python 3.12 (standard library only). Also define a function `selftest()` that checks the "
                    "task's rules with assert statements (one assert per rule or edge case, calling your own "
                    "functions directly). The checker calls selftest() before running the examples, so a failing "
                    "assert shows up as a check failure. Put the stdin-reading code under "
                    "`if __name__ == \"__main__\":` so importing the file does not read stdin"}
FENCE = {"py": "python", "ts": "typescript", "rs": "rust", "vow": "vow", "pyt": "python", "vowt": "vow"}

spent = 0.0
lock = threading.Lock()


def key() -> str:
    for line in (Path.home() / ".config/keys.env").read_text().splitlines():
        if line.startswith("OPENROUTER_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("OPENROUTER_API_KEY missing from ~/.config/keys.env")


def chat(messages: list[dict], budget: float) -> tuple[str, dict]:
    global spent
    with lock:
        if spent > budget:
            raise RuntimeError("budget exhausted")
    body = json.dumps({"model": MODEL, "messages": messages, "max_tokens": 8000, "reasoning": {"enabled": False},
                       "temperature": 0.7, "usage": {"include": True}}).encode()
    for attempt in range(4):
        try:
            req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=body,
                                         headers={"Authorization": f"Bearer {key()}",
                                                  "Content-Type": "application/json",
                                                  "X-Title": "agent-native-lang eval"})
            with urllib.request.urlopen(req, timeout=90) as r:
                d = json.loads(r.read())
            u = d.get("usage", {})
            cost = u.get("cost") or (u.get("prompt_tokens", 0) * PRICE_IN + u.get("completion_tokens", 0) * PRICE_OUT)
            with lock:
                spent += cost
            u["finish_reason"] = d["choices"][0].get("finish_reason")
            return d["choices"][0]["message"].get("content") or "", u
        except Exception as e:  # noqa: BLE001
            if attempt == 3:
                raise
            time.sleep(3 * (attempt + 1))
    raise RuntimeError("unreachable")


def extract(text: str, lang: str) -> str:
    blocks = re.findall(r"```[a-zA-Z0-9_+-]*\n(.*?)```", text, re.S)
    return max(blocks, key=len) if blocks else text


def prompt(task: str, lang: str, ref_doc: str) -> str:
    spec = (HERE / "cases" / task / "spec.md").read_text()
    ex = json.loads((HERE / "cases" / task / "visible.json").read_text())
    exs = "\n".join(f"Example input:\n```\n{c['input']}```\nExpected output:\n```\n{c['output']}```" for c in ex)
    pre = f"{ref_doc}\n\n---\n\n" if ref_doc else ""
    return (f"{pre}Write a complete program in {LANG_NAME[lang]} that reads stdin and writes stdout.\n\n"
            f"## Task\n{spec}\n{exs}\n\nHidden tests cover every rule in the task, not only the examples. "
            f"Reply with the whole program in one ```{FENCE[lang]} code block.")


def check_feedback(ws: Path) -> tuple[bool, str]:
    p = subprocess.run(["python3", str(HERE / "check.py"), str(ws)], capture_output=True, text=True, timeout=300)
    return p.returncode == 0, p.stdout[-3000:]


def one(task: str, lang: str, i: int, outdir: Path, budget: float, ref_doc: str) -> dict:
    ws = outdir / f"{task}-{lang}-{i}"
    ws.mkdir(parents=True, exist_ok=True)
    (ws / "meta.json").write_text(json.dumps({"task": task, "lang": lang}))
    (ws / "examples.json").write_text((HERE / "cases" / task / "visible.json").read_text())
    src = ws / f"solution.{EXT[lang]}"
    msgs = [{"role": "user", "content": prompt(task, lang, ref_doc)}]
    rec: dict = {"task": task, "lang": lang, "sample": i, "usage": []}
    try:
        reply, u = chat(msgs, budget)
    except Exception as e:  # noqa: BLE001
        rec["error"] = str(e)
        return rec
    rec["usage"].append(u)
    src.write_text(extract(reply, lang))
    ok, fb = check_feedback(ws)
    g1 = grade(ws)
    rec.update(attempt1={k: g1[k] for k in ("static_ok", "hidden_passed", "hidden_total")}, visible1=ok)
    (ws / f"attempt1.{EXT[lang]}").write_text(src.read_text())
    if ok:
        rec["attempt2"] = rec["attempt1"]
        rec["repaired"] = None
        return rec
    msgs += [{"role": "assistant", "content": reply},
             {"role": "user", "content": f"The checker reported:\n```\n{fb}\n```\nFix the program. Reply with the "
                                         f"whole corrected program in one ```{FENCE[lang]} code block."}]
    try:
        reply2, u2 = chat(msgs, budget)
    except Exception as e:  # noqa: BLE001
        rec["error2"] = str(e)
        return rec
    rec["usage"].append(u2)
    src.write_text(extract(reply2, lang))
    ok2, _ = check_feedback(ws)
    g2 = grade(ws)
    rec.update(attempt2={k: g2[k] for k in ("static_ok", "hidden_passed", "hidden_total")}, visible2=ok2)
    rec["first_failure"] = "static" if not g1["static_ok"] else "examples"
    return rec


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--langs", default="py,ts,rs")
    ap.add_argument("--tasks", default="")
    ap.add_argument("--samples", type=int, default=5)
    ap.add_argument("--budget", type=float, default=1.0)
    ap.add_argument("--out", default=str(HERE / "runs" / "oneshot-deepseek"))
    ap.add_argument("--ref-doc", default="", help="file prepended to the prompt (language reference)")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    tasks = a.tasks.split(",") if a.tasks else sorted(p.name for p in (HERE / "cases").iterdir())
    ref_doc = Path(a.ref_doc).read_text() if a.ref_doc else ""
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(t, l, i) for t in tasks for l in a.langs.split(",") for i in range(a.samples)]
    done = set()
    if (out / "results.jsonl").exists():
        for line in (out / "results.jsonl").read_text().splitlines():
            d = json.loads(line)
            if "attempt1" in d:
                done.add((d["task"], d["lang"], d["sample"]))
    jobs = [j for j in jobs if j not in done]
    from concurrent.futures import as_completed
    with ThreadPoolExecutor(a.workers) as ex, open(out / "results.jsonl", "a") as f:
        futs = [ex.submit(one, *j, out, a.budget, ref_doc) for j in jobs]
        for fu in as_completed(futs):
            try:
                r = fu.result()
            except Exception as e:  # noqa: BLE001
                print("job failed:", e, flush=True)
                continue
            f.write(json.dumps(r) + "\n"); f.flush()
            a1 = r.get("attempt1", {})
            print(f"{r['task']:9} {r['lang']:3} #{r['sample']} a1 {a1.get('hidden_passed')}/{a1.get('hidden_total')} "
                  f"a2 {r.get('attempt2', {}).get('hidden_passed')}  spent ${spent:.3f}", flush=True)
    print(f"total spent ${spent:.4f}")


if __name__ == "__main__":
    main()
