"""Test triage: when a program's own checks fail, is the check wrong or the code?

See eval/TRIAGE-PREREG.md. Reads the Phase 1 gate audits and run folders, asks
DeepSeek V4.1 Flash for a verdict (TEST = the failing checks are wrong, accept
the code; CODE = repair the code), and scores policies against the audit labels.

    python3 eval/triage.py run [--budget 0.30]   # API calls; writes eval/results/triage.jsonl
    python3 eval/triage.py score                 # local; writes eval/results/triage-summary.json

The key is read by reference from ~/.config/keys.env (OPENROUTER_API_KEY).
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import re
import threading
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "eval" / "results"
OUT = RES / "triage.jsonl"

# Same cheap open-weight model as the Phase 1 runs (picked 2026-11-22, price re-checked 2026-12-14).
MODEL = "deepseek/deepseek-v4.1-flash-1017"

SETS = {  # set name -> (audit file, run folder, folder language tag, source extension, split)
    "pyt": ("gate-audit-pyt.jsonl", "oneshot-deepseek-pyt", "pyt", "py", "main"),
    "vowt": ("gate-audit-vowt.jsonl", "oneshot-deepseek-vowt", "vowt", "vow", "main"),
    "vow02": ("gate-audit-vow02.jsonl", "oneshot-deepseek-vow02", "vow", "vow", "heldout"),
    # Added after the first results, because vow02 has only 1 real catch: fresh pyt runs on the 8 tasks
    # Phase 1 never used (eval/runs/oneshot-deepseek-pyt-heldout). Prompt and rules unchanged.
    "pyt-heldout": ("gate-audit-pyt-heldout.jsonl", "oneshot-deepseek-pyt-heldout", "pyt", "py", "heldout"),
}

LANG_NOTE = {
    "py": "The program is Python. Its own checks are the `assert` lines in `selftest()`, which run before the "
          "program reads input.",
    "vow": "The program is in Vow, a small typed language that compiles to JavaScript. Its own checks are "
           "`example` lines (a claimed input/output pair), `law`s (properties tested on random inputs) and "
           "`requires`/`ensures` contracts (tested on random inputs). The checker runs them all before accepting "
           "the program; a failure shows the check and, for laws and contracts, a counterexample.",
}

PROMPT = """A program was written for the task below, together with its own checks. Some of those checks failed.
Either a failing check is wrong (it claims something the task does not say, or tests inputs the task never
produces), or the code is wrong. Decide which.

{note}

## Task
{spec}

## Program
```
{code}
```

## Failure messages from the checker
```
{diag}
```

For each failing check, work out from the task text alone what the correct behaviour is. Do not assume the
code is right, and do not assume the check is right. Then decide:
- TEST if every failing check contradicts the task, or only tests inputs the task can never produce; the code
  should be accepted with those checks removed.
- CODE if any failing check is consistent with the task, so the code needs fixing.

Explain briefly, then end with exactly one line: `VERDICT: TEST` or `VERDICT: CODE`."""

lock = threading.Lock()
spent = 0.0


def key() -> str:
    for line in (Path.home() / ".config/keys.env").read_text().splitlines():
        if line.startswith("OPENROUTER_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("OPENROUTER_API_KEY missing from ~/.config/keys.env")


def chat(prompt: str, temperature: float, reasoning: bool, budget: float) -> tuple[str, float]:
    global spent
    with lock:
        if spent > budget:
            raise RuntimeError("budget exhausted")
    body = {"model": MODEL, "messages": [{"role": "user", "content": prompt}], "max_tokens": 6000,
            "temperature": temperature, "reasoning": {"enabled": reasoning}, "usage": {"include": True},
            "provider": {"sort": "price"}}
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions",
                                         data=json.dumps(body).encode(),
                                         headers={"Authorization": f"Bearer {key()}",
                                                  "Content-Type": "application/json",
                                                  "X-Title": "agent-native-lang triage"})
            with urllib.request.urlopen(req, timeout=240) as r:
                d = json.loads(r.read())
            cost = float(d.get("usage", {}).get("cost") or 0.0)
            with lock:
                spent += cost
            return d["choices"][0]["message"].get("content") or "", cost
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(4 * (attempt + 1))
    raise RuntimeError(str(last))


def verdict(text: str) -> str:
    m = re.findall(r"VERDICT:\s*\**\s*(TEST|CODE)", text, re.I)
    return m[-1].upper() if m else "NONE"


def cases() -> list[dict]:
    out = []
    for name, (audit, run, tag, ext, split) in SETS.items():
        for line in (RES / audit).read_text().splitlines():
            r = json.loads(line)
            if "kind" not in r:
                continue
            d = ROOT / "eval" / "runs" / run / f"{r['task']}-{tag}-{r['sample']}"
            log = [json.loads(x) for x in (d / "check_log.jsonl").read_text().splitlines() if x.strip()]
            diag = next(x["diag"] for x in log if not x.get("static_ok"))
            out.append({"set": name, "split": split, "task": r["task"], "sample": r["sample"], "kind": r["kind"],
                        "repaired": r["repaired"], "ext": ext,
                        "code": (d / f"attempt1.{ext}").read_text()[:14000], "diag": diag[:4000]})
    return out


ARMS = [("J1", 0.0, False, 0), ("J3", 0.7, False, 0), ("J3", 0.7, False, 1), ("J3", 0.7, False, 2),
        ("JR", 0.0, True, 0)]


def run(budget: float) -> None:
    done = set()
    if OUT.exists():
        for line in OUT.read_text().splitlines():
            r = json.loads(line)
            done.add((r["set"], r["task"], r["sample"], r["arm"], r["k"]))
    jobs = []
    for c in cases():
        p = PROMPT.format(note=LANG_NOTE[c["ext"]], spec=(ROOT / "eval/cases" / c["task"] / "spec.md").read_text(),
                          code=c["code"], diag=c["diag"])
        for arm, temp, reas, k in ARMS:
            if (c["set"], c["task"], c["sample"], arm, k) not in done:
                jobs.append((c, p, arm, temp, reas, k))
    order = {"J1": 0, "JR": 1, "J3": 2}
    jobs.sort(key=lambda j: (order[j[2]], j[5]))  # cheap arms first, in case the budget guard trips
    print(f"{len(jobs)} calls")

    def one(job):
        c, p, arm, temp, reas, k = job
        text, cost = chat(p, temp, reas, budget)
        row = {"set": c["set"], "split": c["split"], "task": c["task"], "sample": c["sample"], "kind": c["kind"],
               "repaired": c["repaired"], "arm": arm, "k": k, "verdict": verdict(text), "cost": cost, "reply": text}
        with lock:
            with open(OUT, "a") as f:
                f.write(json.dumps(row) + "\n")
        return row

    with cf.ThreadPoolExecutor(8) as ex:
        for i, fut in enumerate(cf.as_completed([ex.submit(one, j) for j in jobs]), 1):
            try:
                fut.result()
            except Exception as e:  # noqa: BLE001
                print("error:", e)
            if i % 50 == 0:
                print(f"{i}/{len(jobs)} spent ${spent:.3f}")
    print(f"done, spent ${spent:.4f}")


def score() -> None:
    rows = [json.loads(x) for x in OUT.read_text().splitlines()]
    by = {}
    for r in rows:
        by.setdefault((r["set"], r["task"], r["sample"]), {"kind": r["kind"], "repaired": r["repaired"],
                                                           "split": r["split"]}).setdefault(r["arm"], []).append(
            r["verdict"])

    def accept(arm: str, v: dict) -> bool:
        vs = v.get(arm, [])
        if arm == "J3":
            return len(vs) == 3 and all(x == "TEST" for x in vs)
        return bool(vs) and vs[0] == "TEST"

    policies = {"trust the check": lambda v: False, "ignore the check": lambda v: True,
                "oracle": lambda v: v["kind"] == "false_alarm"}
    for arm in ["J1", "J3", "JR"]:
        policies[f"triage {arm}"] = (lambda a: lambda v: accept(a, v))(arm)
    summary = {"model": MODEL, "spend": round(sum(r["cost"] for r in rows), 4), "splits": {}}
    for split in ["main", "heldout"]:
        items = [v for v in by.values() if v["split"] == split]
        fa = sum(v["kind"] == "false_alarm" for v in items)
        res = {}
        for name, pol in policies.items():
            correct = bugs = rescued = let_through = right = 0
            for v in items:
                acc = pol(v)
                fa_ = v["kind"] == "false_alarm"
                right += acc == fa_
                if acc:
                    correct += fa_
                    bugs += not fa_
                    rescued += fa_
                    let_through += not fa_
                else:
                    correct += bool(v["repaired"])
            res[name] = {"correct": correct, "shipped_bugs": bugs, "false_alarms_accepted": rescued,
                         "real_bugs_accepted": let_through, "accuracy": round(right / len(items), 3)}
        t, o = res["trust the check"]["correct"], res["oracle"]["correct"]
        for v in res.values():
            v["gap_closed"] = round((v["correct"] - t) / (o - t), 3) if o != t else None
        summary["splits"][split] = {"n": len(items), "false_alarms": fa, "real_catches": len(items) - fa,
                                    "policies": res}
    (RES / "triage-summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "score", "cases"])
    ap.add_argument("--budget", type=float, default=0.30)
    a = ap.parse_args()
    if a.cmd == "run":
        run(a.budget)
    elif a.cmd == "cases":
        cs = cases()
        print(len(cs), sum(c["kind"] == "false_alarm" for c in cs))
    else:
        score()


if __name__ == "__main__":
    main()
