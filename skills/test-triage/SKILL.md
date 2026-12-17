---
name: test-triage
description: When a test or self-check you wrote fails, decide whether the test or the code is wrong before you change anything. Use it whenever your own new test, assert, example, property or contract fails against code you just wrote, and before "fixing" the code to satisfy it.
---

# Test triage

When an agent's own new check fails, the check is often the thing that's wrong.
In our measurements with a cheap model, the failing self-check was wrong in 88
of 110 cases. When the code was "fixed" to satisfy the check, 31 of those 88
correct programs still failed their own wrong checks after one repair round.

Before you change code because your own check failed, triage it.

## Steps

1. **Collect** three things: the task or spec text, the code, and the exact
   failure (the check, the expected and actual values, and any counterexample).
2. **For each failing check, work out the correct behaviour from the spec
   alone.** Assume neither that the code is right nor that the check is right.
   Quote the spec sentence you rely on.
3. **Decide:**
   - **TEST:** every failing check contradicts the spec, or only tests inputs
     the spec says can never occur. Fix or delete those checks and keep the
     code.
   - **CODE:** at least one failing check matches the spec. Fix the code.
4. **Be conservative when the stakes are high.** Get three independent
   verdicts, for example three fresh samples, and keep the code only if all
   three say TEST.
5. **Keep in mind that a wrong check doesn't prove the code right.** It only
   means this check found nothing. If the code is risky, add a corrected check
   for the same rule and run it before accepting.

## Measured (DeepSeek V4.1 Flash; agent-native-lang, eval/TRIAGE.md)

- **Main set, 110 failed self-checks:**
  - Trusting the check ended with 69 correct programs and 3 shipped bugs.
  - Triage ended with 95 correct and 4–6 shipped bugs. That closes 84% of the
    gap to a perfect judge.
  - Always accepting the code gets 88 correct but ships 22 bugs.
- **Held-out, 21 failures:** triage got 20 correct, against 12 for trusting the
  check. These sets have only 2 real bugs between them.
- **Where it works best:** Python asserts (1 of 12 real bugs let through).
- **Where it's weakest:** properties and contracts in an unfamiliar language
  (5 of 10 let through). In every let-through the check really was wrong, but
  the code had another bug.
- **When to use it:** only when your checks are usually wrong, as with fresh
  self-written tests. Per 100 failed checks, compared with trusting the check:
  - at an 80% false-alarm rate (measured): +24 correct programs, +2.7 shipped
    bugs;
  - at 70%: +20 correct, +4.1 bugs;
  - at 50%: +13 correct, +6.8 bugs;
  - at 30%: +6 correct, +9.5 bugs.
  When checks are usually right, trust them.
