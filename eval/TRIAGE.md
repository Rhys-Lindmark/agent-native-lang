# Test triage: results

**Question:** when a cheap model's own check fails, can the same model tell
whether the check or the code is wrong? Pre-registration:
[TRIAGE-PREREG.md](TRIAGE-PREREG.md), committed before any call. Data:
`results/triage.jsonl` and `results/triage-summary.json`. Code:
`triage.py`.

- **Model:** DeepSeek V4.1 Flash.
- **Input:** the spec, the program and the checker's failure message. No hidden
  tests, labels or repair results.
- **Spend:** $0.27 for triage calls, plus $0.04 to generate one held-out set.
- **Review:** a fresh red-team reproduced every number. Its corrections are
  applied below.

## Main set: 110 failed self-checks from Phase 1

The 110 failures are 88 false alarms (the check was wrong) and 22 real
catches. A "real catch" means the program fails hidden tests.

| policy | correct programs | shipped bugs | flagged failures |
|---|---|---|---|
| trust the check (repair; current) | 69 | 3 | 38 |
| ignore the check (always accept) | 88 | 22 | 0 |
| **triage J1** (one judgement) | **95** | **6** | 9 |
| triage J3 (accept only if 3 of 3 say the check is wrong) | 95 | 4 | 11 |
| triage JR (reasoning on) | 94 | 6 | 10 |
| oracle (accept exactly the false alarms) | 100 | 3 | 7 |

- **What trusting the check costs:** its 69 correct programs are 57 of the 88
  false alarms plus 12 of the 22 real catches. The other 31 false alarms were
  correct programs that still failed their own wrong checks after one repair
  round, so they ended as flagged failures.
- **Against trusting the check:** triage closes 84% of the gap between trusting
  the check and a perfect judge. It gives 26 more correct programs for 3 more
  shipped bugs. The 95% interval for gap closed is 67–95%, from a bootstrap
  over tasks.
- **Against always accepting:** triage gives 7 more correct programs
  (bootstrap interval −2 to +18, so not robust) and 16 fewer shipped bugs,
  which is robust. Most of triage's value over "always accept" is the bugs it
  stops, not extra correct programs.
- **The three arms are indistinguishable:**
  - Their differences come down to replies that hit the 6,000-token cap with no
    verdict: J1 3, J3 7, JR 9.
  - JR's reasoning often used up the whole budget, so "reasoning doesn't help"
    is untested.
  - J3 is the conservative choice (4 bugs against 6), at three times the cost.
  - Verdicts are read only from the reply's last line. With that rule the 3-of-3
    vote is 95 correct, not the 97 a looser parse gave.

**By language:**
- Python asserts: J1 accepts 40 of 44 false alarms and lets 1 of 12 real bugs
  through.
- Vow examples, laws and contracts: 40 of 44, and 5 of 10 bugs through.
- The intervals overlap (Fisher p = 0.06), and 3 of the 5 Vow cases are one
  task (csvsum).

**What triage cannot catch:** in every let-through the red-team read, the
failing check really was wrong, but the code had a different bug. Triage judges
the failing check, so it cannot see a bug that no check covers. In 5 of the 6
let-throughs, the trust-and-repair loop failed too. In 3 of those, the repaired
program shipped a bug anyway.

## Held-out (small)

| set | n (false alarms / real catches) | trust | always accept | triage J1 | triage J3 |
|---|---|---|---|---|---|
| Vow v0.2, pre-registered | 11 (10 / 1) | 8 correct, 0 bugs | 10, 1 | 10, 1 | 10, 1 |
| Python on 8 tasks never used in Phase 1 (added after the first results, prompt unchanged) | 10 (9 / 1) | 4, 0 | 9, 1 | **10, 0** | **10, 0** |

- **The pre-registered set** has only one real catch. On it, triage ties
  always-accept.
- **Why the second set was added:** to get unseen tasks, after the first
  results. Triage judged all 10 correctly.
- **Six of its 9 false alarms** never got past their own wrong checks in the one
  repair round.
- **Bug detection:** two real catches can't measure it. The held-out sets mainly
  confirm the false-alarm side.

## When it pays: the false-alarm base rate

Here 80% of failing self-checks were wrong. The trade-off changes with that
rate. The table uses the main set's per-class rates for J1, versus trusting the
check, per 100 failed checks:

| false-alarm rate | extra correct programs | extra shipped bugs |
|---|---|---|
| 30% | +6 | +9.5 |
| 50% | +13 | +6.8 |
| 70% | +20 | +4.1 |
| 80% (measured) | +24 | +2.7 |
| 90% | +27 | +1.4 |

Triage is a clear win when checks are usually wrong, as with a cheap model
writing its own tests. It's a bad trade when checks are usually right.

## Caveats

- **Labels:** labels mean "passes the hidden tests", which is weaker than
  correct per the spec. In 2 of the 3 false alarms J1 sent to repair that the
  red-team read, the check was actually right but the hidden tests didn't cover
  the case. One was a bare `weekday` line in dates; the other was tabs in wrap.
  The judge is better than its score says.
- **Repair results:** CODE verdicts use Phase 1's actual one-round repair. A
  repair told "the code is wrong" might do better. Neither direction was
  tested.
- **Model output in the prompt:** Vow counterexamples print the program's
  result, so some of the program's output reaches the judge.

## Recommendation

Ship it as a skill: [../skills/test-triage/SKILL.md](../skills/test-triage/SKILL.md).

- **Use it for:** the agent's own fresh checks.
- **Rule:** the 3-of-3 vote for safety, or one call when cost matters.
- **After accepting:** add a corrected check for the same rule, because a wrong
  check does not prove the code right.
- **Next experiment:** more real catches, plus a whole-program review arm aimed
  at "wrong check, buggy program".
