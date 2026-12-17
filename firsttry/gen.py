"""Generate programs for the cross-language first-try run (OpenRouter calls only).

    nice -n 15 python3 firsttry/gen.py ping
    nice -n 15 python3 firsttry/gen.py round1 --samples 2 --budget 0.9
    (push; GitHub Actions grades; download graded-*.jsonl into firsttry/graded/)
    nice -n 15 python3 firsttry/gen.py round2 --budget 0.5

Round 1 asks each model for each (task, language) program `samples` times.
Round 2 takes every attempt that failed a visible example or failed to build
and sends the grader's feedback once (attempt2). For the probe model it also
sends a stripped version that only says which kind of failure it was
(attempt2s), to separate "the error message helped" from "any retry helps".
Nothing here compiles or runs model code: that happens only in Actions.
The key is read by reference from ~/.config/keys.env (OPENROUTER_API_KEY).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from langs import CORE, DREADED, LANGS, TASKS  # noqa: E402

CASES = ROOT / "eval" / "cases"
RUNS = HERE / "runs"

# Cheap open-weight models, one per family, each under $1/M output tokens.
# Picked 2026-12-16 from https://openrouter.ai/api/v1/models (prices per M tokens, in / out):
MODELS = {
    # Rhys's default cheap coding model across projects. $0.045 / $0.25.
    "deepseek-v4.1-flash": "deepseek/deepseek-v4.1-flash-1017",
    # Mistral's small model, a European family. $0.15 / $0.60. (GLM-5.3 Flash and MiniMax M3.1 Flash
    # were the first picks, but their endpoints refuse to turn reasoning off, and every model here runs without it.)
    "mistral-small-2603": "mistralai/mistral-small-2603",
    # Alibaba's current flash model (stable since 2026-08, not the day-old "next"). $0.15 / $0.47.
    "qwen3.8-flash": "qwen/qwen3.8-flash",
    # Google's open-weight model, a non-Chinese family. $0.20 / $0.40.
    "gemma-4-31b": "google/gemma-4-31b-it",
}
# Gets the PHP/Perl probe and the stripped-feedback arm.
PROBE = "deepseek-v4.1-flash"

STRIPPED = {
    "build": "The program failed to build.",
    "wrong": "The program printed the wrong output on one of the examples.",
    "crash": "The program exited with an error on one of the examples.",
    "timeout": "The program timed out on one of the examples.",
}

spent = 0.0
lock = threading.Lock()


def key() -> str:
    for line in (Path.home() / ".config/keys.env").read_text().splitlines():
        if line.startswith("OPENROUTER_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("OPENROUTER_API_KEY missing from ~/.config/keys.env")


def chat(model: str, messages: list[dict], budget: float, max_tokens: int = 8000) -> tuple[str, dict]:
    global spent
    with lock:
        if spent > budget:
            raise RuntimeError("budget exhausted")
    body = json.dumps({"model": MODELS[model], "messages": messages, "max_tokens": max_tokens,
                       "reasoning": {"enabled": False}, "temperature": 0.7, "usage": {"include": True},
                       # cheapest provider first: list prices are per cheapest provider, default routing cost ~2x
                       "provider": {"sort": "price"}}).encode()
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=body,
                                         headers={"Authorization": f"Bearer {key()}", "Content-Type": "application/json",
                                                  "X-Title": "agent-native-lang firsttry"})
            with urllib.request.urlopen(req, timeout=180) as r:
                d = json.loads(r.read())
            u = d.get("usage", {})
            cost = float(u.get("cost") or 0.0)
            with lock:
                spent += cost
                with open(HERE / "spend.jsonl", "a") as f:
                    f.write(json.dumps({"model": model, "cost": cost, "in": u.get("prompt_tokens"),
                                        "out": u.get("completion_tokens"), "t": time.time()}) + "\n")
            u["finish_reason"] = d["choices"][0].get("finish_reason")
            u["provider"] = d.get("provider")
            return d["choices"][0]["message"].get("content") or "", u
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(4 * (attempt + 1))
    raise RuntimeError(f"{model}: {last}")


def extract(text: str, fence: str) -> str:
    blocks = re.findall(r"```([a-zA-Z0-9_+#-]*)[^\n]*\n(.*?)```", text, re.S)
    if not blocks:
        return text
    same = [b for lang, b in blocks if lang.lower() in (fence, LANG_ALIASES.get(fence, fence))]
    return max(same or [b for _, b in blocks], key=len)


LANG_ALIASES = {"python": "py", "typescript": "ts", "javascript": "js", "rust": "rs", "cpp": "c++", "perl": "pl"}


def prompt(task: str, lang: str) -> str:
    spec = (CASES / task / "spec.md").read_text()
    ex = json.loads((CASES / task / "visible.json").read_text())
    exs = "\n".join(f"Example input:\n```\n{c['input']}```\nExpected output:\n```\n{c['output']}```" for c in ex)
    L = LANGS[lang]
    return (f"Write a complete program in {L['name']} that reads stdin and writes stdout.\n\n"
            f"## Task\n{spec}\n{exs}\n\nHidden tests cover every rule in the task, not only the examples. "
            f"Always exit with status 0, including after printing an error line such as `ERR`. "
            f"Reply with the whole program in one ```{L['fence']} code block.")


def cells(samples: int) -> list[tuple[str, str, str, int]]:
    out = []
    for model in MODELS:
        langs = CORE + (DREADED if model == PROBE else [])
        for task in TASKS:
            for lang in langs:
                for s in range(samples):
                    out.append((model, task, lang, s))
    return out


def ws(model: str, task: str, lang: str, s: int | str) -> Path:
    return RUNS / model / task / lang / (s if isinstance(s, str) else f"s{s}")


def round1(model: str, task: str, lang: str, s: int, budget: float) -> str:
    d = ws(model, task, lang, s)
    ext = LANGS[lang]["ext"]
    if (d / f"attempt1.{ext}").exists():
        return "skip"
    p = prompt(task, lang)
    reply, u = chat(model, [{"role": "user", "content": p}], budget)
    d.mkdir(parents=True, exist_ok=True)
    (d / "chat1.json").write_text(json.dumps({"model": MODELS[model], "prompt": p, "reply": reply, "usage": u}))
    (d / f"attempt1.{ext}").write_text(extract(reply, LANGS[lang]["fence"]))
    return "ok"


def round2(row: dict, budget: float) -> str:
    model, task, lang, s = row["model"], row["task"], row["lang"], row["sample"]
    d = ws(model, task, lang, s)
    ext = LANGS[lang]["ext"]
    c1 = json.loads((d / "chat1.json").read_text())
    fence = LANGS[lang]["fence"]
    arms = [("attempt2", row["feedback"])]
    if model == PROBE:
        arms.append(("attempt2s", STRIPPED[row["feedback_kind"]]))
    done = []
    for name, fb in arms:
        if (d / f"{name}.{ext}").exists():
            continue
        msgs = [{"role": "user", "content": c1["prompt"]}, {"role": "assistant", "content": c1["reply"]},
                {"role": "user", "content": f"The checker reported:\n```\n{fb}\n```\nFix the program. Reply with the "
                                            f"whole corrected program in one ```{fence} code block."}]
        reply, u = chat(model, msgs, budget)
        (d / f"chat{name[7:]}.json").write_text(json.dumps({"feedback": fb, "reply": reply, "usage": u}))
        (d / f"{name}.{ext}").write_text(extract(reply, fence))
        done.append(name)
    return ",".join(done) or "skip"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["ping", "round1", "round2", "plan"])
    ap.add_argument("--samples", type=int, default=2)
    ap.add_argument("--budget", type=float, default=1.0)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--models", default=",".join(MODELS))
    a = ap.parse_args()
    keep = set(a.models.split(","))
    if a.cmd == "ping":
        for m in MODELS:
            if m in keep:
                t0 = time.time()
                reply, u = chat(m, [{"role": "user", "content": "Reply with one ```python code block that prints 1."}],
                                a.budget, max_tokens=200)
                print(m, round(time.time() - t0, 1), "s", u.get("prompt_tokens"), u.get("completion_tokens"),
                      u.get("cost"), repr(reply[:80]))
        return
    if a.cmd == "plan":
        cs = [c for c in cells(a.samples) if c[0] in keep]
        print(len(cs), "round-1 calls")
        return
    if a.cmd == "round1":
        jobs = [c for c in cells(a.samples) if c[0] in keep]

        def go(c):
            try:
                return c, round1(*c, a.budget)
            except Exception as e:  # noqa: BLE001
                return c, f"error: {e}"
    else:
        rows = []
        for f in sorted((HERE / "graded").glob("graded-*.jsonl")):
            rows += [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
        jobs = [r for r in rows if r["attempt"] == "attempt1" and not r["visible_pass"] and r["model"] in keep]

        def go(r):
            try:
                return (r["model"], r["task"], r["lang"], r["sample"]), round2(r, a.budget)
            except Exception as e:  # noqa: BLE001
                return (r["model"], r["task"], r["lang"], r["sample"]), f"error: {e}"
    print(f"{len(jobs)} jobs", flush=True)
    errors = 0
    with ThreadPoolExecutor(a.workers) as ex:
        for i, (c, st) in enumerate(ex.map(go, jobs), 1):
            errors += st.startswith("error")
            if st.startswith("error") or i % 100 == 0:
                print(f"{i}/{len(jobs)} {c} {st}  spent ${spent:.3f}", flush=True)
    print(f"done, {errors} errors, spent ${spent:.4f}")


if __name__ == "__main__":
    main()
