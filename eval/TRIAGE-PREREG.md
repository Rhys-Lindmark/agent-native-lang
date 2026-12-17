# Test triage: pre-registration

Written and committed 2026-12-16, before any triage call.

## Question

In Phase 1, when a cheap model's own checks (Python `selftest()` asserts, and
Vow examples, laws and contracts) failed, the check was wrong 88 times out of
110 (`eval/results/gate-audit-{pyt,vowt}.jsonl`). The current policy trusts the
check and sends the code back for repair. That wastes a round, and in 31 of the
88 false alarms the repair broke a program that had been correct.

Can a cheap model **triage** a failure: decide whether the checks or the code
are wrong, so that a correct program is accepted and only buggy code is sent
back?

## Data (fixed)

- **Development and main set:** the 110 audited failures from the pyt (56) and
  vowt (54) one-shot runs. Each has a ground-truth label:
  - `false_alarm`: the program passes every hidden test with its checks
    stripped;
  - `real_catch`: it doesn't.
- **Held-out:** the 11 audited Vow v0.2 failures
  (`gate-audit-vow02.jsonl`: 10 false alarms, 1 real catch). These are small.
  The v0/v0.1 audits are excluded because their contracts weren't stripped.
- **Triage input:** the task spec, the first-attempt program and the checker's
  failure messages (first failing check log). The model does not see hidden
  tests, labels or the program's actual output.

## Methods (prompt fixed in `eval/triage.py`; no tuning after results)

The model is DeepSeek V4.1 Flash, the same as the Phase 1 runs.

- **J1:** one judgement, temperature 0, no reasoning.
- **J3:** three judgements at temperature 0.7. Accept only if all three say the
  checks are wrong (conservative).
- **JR:** one judgement with reasoning enabled.

Each verdict is TEST (the failing checks contradict the spec; accept the code
with them removed) or CODE (send the code back for repair). A reply with no
parseable verdict counts as CODE.

## Outcome (computed from existing data; no new repair runs)

For each policy, the final program is:

- accepted on a false alarm → correct;
- accepted on a real catch → a shipped bug;
- sent to repair → whatever Phase 1's actual repair attempt produced (the
  `repaired` field).

Baselines:

- **trust the check:** always repair (the current policy);
- **ignore the check:** always accept;
- **oracle:** accept exactly the false alarms.

Primary metric: correct final programs out of 110, with the number of shipped
bugs reported alongside. Secondary metrics:

- triage accuracy;
- false alarms rescued, out of 88;
- real bugs let through, out of 22;
- the same metrics on the held-out 11.

**Gap closed** = (policy − trust) / (oracle − trust), on correct final programs.

Budget: at most $0.35 of OpenRouter spend.
