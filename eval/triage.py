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


def strict_verdict(text: str) -> str:
    """The verdict on the reply's last non-empty line (the prompt asks for exactly that); else NONE."""
    lines = [x for x in text.strip().splitlines() if x.strip()]
    m = re.search(r"VERDICT:\s*\**\s*(TEST|CODE)", lines[-1], re.I) if lines else None
    return m.group(1).upper() if m else "NONE"


def repair_outcomes() -> dict:
    """What Phase 1's one repair round produced: correct (passes hidden tests), shipped_bug (passes its own
    checks but fails hidden tests, so it would ship), or flagged (still fails its own checks)."""
    out = {}
    for name, (_, run, _, _, _) in SETS.items():
        for line in (ROOT / "eval" / "runs" / run / "results.jsonl").read_text().splitlines():
            d = json.loads(line)
            a2 = d.get("attempt2")
            if not a2:
                continue
            if str(a2["hidden_passed"]) == str(a2["hidden_total"]):
                o = "correct"
            elif str(a2.get("static_ok")) == "True":
                o = "shipped_bug"
            else:
                o = "flagged"
            out[(name, d["task"], d["sample"])] = o
    return out


def score() -> None:
    rows = [json.loads(x) for x in OUT.read_text().splitlines()]
    rep = repair_outcomes()
    by = {}
    for r in rows:
        k = (r["set"], r["task"], r["sample"])
        v = by.setdefault(k, {"set": r["set"], "kind": r["kind"], "repair": rep.get(k, "flagged")})
        v.setdefault(r["arm"], []).append(strict_verdict(r["reply"]))

    def accept(arm: str, v: dict) -> bool:
        vs = v.get(arm, [])
        if arm == "J3":
            return len(vs) == 3 and all(x == "TEST" for x in vs)
        return bool(vs) and vs[0] == "TEST"

    policies = {"trust the check": lambda v: False, "ignore the check": lambda v: True,
                "oracle": lambda v: v["kind"] == "false_alarm"}
    for arm in ["J1", "J3", "JR"]:
        policies[f"triage {arm}"] = (lambda a: lambda v: accept(a, v))(arm)

    def evaluate(items: list[dict]) -> dict:
        res = {}
        for name, pol in policies.items():
            c = {"correct": 0, "shipped_bugs": 0, "flagged_failures": 0, "false_alarms_accepted": 0,
                 "real_catches_accepted": 0}
            for v in items:
                fa = v["kind"] == "false_alarm"
                if pol(v):
                    c["correct" if fa else "shipped_bugs"] += 1
                    c["false_alarms_accepted" if fa else "real_catches_accepted"] += 1
                else:
                    c[{"correct": "correct", "shipped_bug": "shipped_bugs", "flagged": "flagged_failures"}[
                        v["repair"]]] += 1
            arm = name.split()[-1]
            if name.startswith("triage"):
                c["no_verdict_replies"] = sum(x == "NONE" for v in items for x in v.get(arm, []))
            res[name] = c
        t, o = res["trust the check"]["correct"], res["oracle"]["correct"]
        for c in res.values():
            c["gap_closed"] = round((c["correct"] - t) / (o - t), 3) if o != t else None
        return {"n": len(items), "false_alarms": sum(v["kind"] == "false_alarm" for v in items),
                "real_catches": sum(v["kind"] == "real_catch" for v in items), "policies": res}

    vals = list(by.values())
    groups = {"main (pyt + vowt, 110)": [v for v in vals if v["set"] in ("pyt", "vowt")],
              "main: pyt only": [v for v in vals if v["set"] == "pyt"],
              "main: vowt only": [v for v in vals if v["set"] == "vowt"],
              "held-out, pre-registered (vow02)": [v for v in vals if v["set"] == "vow02"],
              "held-out, added after first results (pyt on 8 unseen tasks)": [v for v in vals
                                                                               if v["set"] == "pyt-heldout"]}
    summary = {"model": MODEL, "spend_triage_calls": round(sum(r["cost"] for r in rows), 4),
               "verdict_parse": "last non-empty line must read VERDICT: TEST or VERDICT: CODE; anything else "
                                "counts as CODE (send to repair)",
               "groups": {g: evaluate(items) for g, items in groups.items()}}

    # How the trade-off depends on the false-alarm base rate (per-class rates from the main set, J1).
    main = groups["main (pyt + vowt, 110)"]
    fa_items = [v for v in main if v["kind"] == "false_alarm"]
    rc_items = [v for v in main if v["kind"] == "real_catch"]
    acc_fa = [v for v in fa_items if accept("J1", v)]
    acc_rc = [v for v in rc_items if accept("J1", v)]
    a_fa, a_rc = len(acc_fa) / len(fa_items), len(acc_rc) / len(rc_items)
    # Conditional on being accepted: what trust-and-repair would have produced for those same programs
    # (the programs triage accepts are not a random sample, so unconditional repair rates would mislead).
    r_fa = sum(v["repair"] == "correct" for v in acc_fa) / len(acc_fa)
    r_rc = sum(v["repair"] == "correct" for v in acc_rc) / len(acc_rc)
    s_rc = sum(v["repair"] == "shipped_bug" for v in acc_rc) / len(acc_rc)
    table = []
    for base in [0.3, 0.5, 0.7, 0.8, 0.9]:
        gain = base * a_fa * (1 - r_fa) - (1 - base) * a_rc * r_rc  # extra correct per failure vs trust
        extra_bugs = (1 - base) * a_rc * (1 - s_rc)  # extra shipped bugs per failure vs trust
        table.append({"false_alarm_rate": base, "extra_correct_per_100": round(100 * gain, 1),
                      "extra_shipped_bugs_per_100": round(100 * extra_bugs, 1)})
    summary["base_rate_tradeoff_J1_vs_trust"] = {
        "rates": {"accept_false_alarm": round(a_fa, 3), "accept_real_catch": round(a_rc, 3),
                  "repair_fixes_accepted_false_alarm": round(r_fa, 3),
                  "repair_fixes_accepted_real_catch": round(r_rc, 3),
                  "repair_ships_accepted_real_catch": round(s_rc, 3)},
        "table": table}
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
