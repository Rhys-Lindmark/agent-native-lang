# What makes a language agent-native?

https://ai.rhyslindmark.com/agent-native · December 2026 · Source and raw data: https://github.com/Rhys-Lindmark/agent-native-lang

I tested Python, TypeScript, Rust and a new language built for agents (Vow) on
17 tasks, with 1,300 one-shot samples from a cheap model (DeepSeek V4.1 Flash)
and 42 Claude agent runs.
- The new language mostly cost passes.
- What cut shipped bugs was making code pass tests the model wrote itself.
- Those tests turned out to be wrong more often than the code.

**The short answer.** On these tasks, an agent-native language is one that:
- the model already writes fluently;
- makes code pass the model's own examples before it is accepted;
- gives errors that say how to fix them;
- and, the missing piece, helps the agent tell a wrong test from wrong code.

## Bugs that ship

Share of injected bugs that get past every check the agent sees and are caught
only by hidden tests. It covers the 11 tasks every language has. Mutants cluster
within about 33 solutions per language, so gaps of a few points mean little.

| toolchain | model's own tests must pass? | bugs | ship |
|---|---|---|---|
| Python | no | 386 | 16% |
| TypeScript | no | 393 | 19% |
| Rust | no | 340 | 21% |
| Vow, programs with no examples | no | 224 | 20% |
| Python + model-written asserts | yes | 407 | 2% |
| Vow, programs with examples | yes | 183 | 2% |
| Vow, asked for examples and laws | yes | 404 | 7% |

Paired comparison (same Python solutions, same injected bugs, 14 tasks):
- **13 of 506 ship** when the model's asserts must pass.
- **97 of 506 ship** when the asserts are removed.

These rates are measured on solutions whose asserts were already right.

## What the data says

1. **Model-written tests that must pass cut shipped bugs from about 19% to 3%**:
   - 2% for Python + asserts, and for Vow programs that contain examples;
   - 16–21% for Python, TypeScript and Rust, which can't be told apart.
2. **When those tests fail, they are usually wrong.** Of 56 first attempts that
   failed their own Python asserts, 44 had correct code and a wrong test.
   - So the gate cuts first-try passes from 92% to 64%.
   - One repair turn mostly closes the gap: 93% vs 88%.
3. **Properties didn't beat plain examples.** Asked for examples and laws in Vow,
   the model wrote a median of 21 examples and 5 laws per program.
   - First try fell to 15%, and 7% of bugs still shipped.
   - Of the 11 real bugs Vow's self-checks caught, 8 were caught by a plain
     example.
4. **Unfamiliar syntax costs passes, and accepting what the model writes buys
   much of it back.**
   - Vow went 25% → 39% → 61% first try over three versions.
   - On 3 tasks written before the last version existed, it went from 8 to 17
     of 30. Python got 29 of 30.
5. **Strong agents with a checker loop saturate, whatever the language.**
   - Claude Sonnet and Haiku passed 40 of 42 cells, one run each, including Vow
     from a 2.6k-token reference.
   - The new language cost them 6–11k extra tokens, not correctness.
6. **A moving ecosystem costs like a new language.** About 31 of TypeScript's 39
   first-try compile failures used Deno 1 stdin APIs that Deno 2 removed.

## First try on unseen tasks (held-out set 2, 30 runs each)

| language | first try |
|---|---|
| Python | 29/30 |
| Rust | 28/30 |
| TypeScript | 23/30 |
| Vow v0.2 | 17/30 |
| Vow v0.1 | 8/30 |
| Python + asserts | 18/30 |
| Vow v0.2 + examples and laws | 0/30 |

## The adversarial case held up

The strongest case against new languages for agents has five parts:
- incumbents are good enough;
- gradual typing took the cheap win;
- the training-data moat compounds;
- verification is reaching binaries;
- specs are expensive and often wrong.

On these tasks all five held. Python was the best first-try language overall and on three of
four task sets (Rust led on held-out 1). Vow started 70 points behind and closed to 40 behind on unseen tasks.
The one thing it was built to do better came from model-written examples, and
Python asserts did that just as well. This harness can't see effects or blast
radius in multi-module code.

## Vow, the prototype

What Vow has:
- inferred static types, with effects in signatures;
- `var` on any parameter a function mutates;
- exact integers, with no `/` or `%`;
- `requires`/`ensures` contracts;
- `example`s, and `law`s checked by seeded property search with shrinking;
- a `fix:` line on every error.

It compiles to JavaScript. Its whole reference is about 2.6k tokens:
https://github.com/Rhys-Lindmark/agent-native-lang/blob/main/vow/LANG.md

| version | what changed | first try, all | first try, held-out 2 |
|---|---|---|---|
| v0 | initial design (11 tasks) | 25% | n/a |
| v0.1 | accepts `;`, `&&`/`!`, inline record types, hex, `\u` | 39% | 27% |
| v0.2 | tuples, aliases, block expressions, map literals, nested fns, reassignable `let` | 61% | 57% |
| v0.2 + asked for examples and laws | prompt only | 15% | 0% |

About half of v0.2's gain is the compiler accepting more. The rest is the
rewritten reference and new samples.

Vow's guardrails were the first error in 17 of v0.2's 55 failed checks, but
removing them would have turned only 6 into passes.

## Tested: first try by language

A second run asked four cheap open models (DeepSeek V4.1 Flash, Qwen 3.8 Flash,
Gemma 4 31B, Mistral Small) for each of 25 tasks in seven languages, twice
each. Programs were compiled and tested against hidden cases in GitHub
Actions, and each failure got one round of feedback. The table covers the 21
tasks with no numbers past 64 bits (n = 168 per language, 95% intervals). The
design was pre-registered and the numbers red-teamed.

| Language | First try | 95% interval | After one round of feedback |
|---|---|---|---|
| Python | 74% | 67–80 | 76% |
| JavaScript | 72% | 65–78 | 76% |
| TypeScript | 71% | 64–77 | 76% |
| C++ | 65% | 58–72 | 73% |
| Rust | 61% | 54–68 | 73% |
| Go | 59% | 51–66 | 74% |
| C | 48% | 40–55 | 61% |

- **Python vs Rust:** Python beats Rust by 13 points on the first try (95%
  interval 4 to 22, paired on the same tasks).
- **After feedback:** the six languages other than C end up within 4 points of
  each other. Compiled languages gain the most because build errors get fixed
  more often (44%) than wrong output (32%).
- **Where the build failures come from:**
  - Go: 20 of 29 were unused variables or imports.
  - C: 17 of 29 were missing headers.
  - Rust: the borrow checker caused only about 15%.
- **The strongest model:** the languages are nearly tied (Rust 39 of 42,
  Python and C++ 38 each). So the models' stated love of Rust may say more about
  strong models than about the language.
- **Dreaded languages:** PHP did fine on DeepSeek (86%); Perl did not (57%).
- **Against the survey:** models' self-reports get the top right (Python) and
  the rest wrong. They rank Go second for working first try and call
  JavaScript failure-prone, but tested, JavaScript beats Go by 13 points (95%
  interval 5 to 21).

Data: https://github.com/Rhys-Lindmark/agent-native-lang/blob/main/firsttry/results.json

## Built: test triage

A failing self-check was wrong four times in five. So the same cheap model now
reads the spec, the program and the failure, and decides whether the check or
the code is wrong, before anything gets repaired. Results on Phase 1's 110
failed self-checks (pre-registered and red-teamed):

| Policy | Correct programs | Shipped bugs |
|---|---|---|
| Trust the check, repair the code (before) | 69 | 3 |
| Ignore the check | 88 | 22 |
| **Triage** (one judgement) | **95** | **6** |
| Triage, accept only if 3 of 3 agree | 95 | 4 |
| Perfect judge | 100 | 3 |

- **Gap closed:** 84% (95% interval 67–95%), at about $0.0004 per failure.
- **Held-out:** on fresh Python runs of unseen tasks, all 10 failures were
  judged correctly.
- **By check type:** strongest on Python asserts (1 of 12 real bugs let
  through), weaker on laws and contracts (5 of 10).
- **What it can't catch:** in every let-through the check really was wrong, but
  the code had another bug.
- **When it pays:** only when checks are usually wrong. At 80% false alarms it
  adds 24 correct programs per 100 failures for 2.7 extra shipped bugs; at 30%
  it's a loss.

Skill: https://github.com/Rhys-Lindmark/agent-native-lang/blob/main/skills/test-triage/SKILL.md
Write-up: https://github.com/Rhys-Lindmark/agent-native-lang/blob/main/eval/TRIAGE.md

## What to build next

1. **Test triage as a first-class tool.** Now built and measured (above). Next,
   test it on more real bugs, and add a whole-program review.
2. **Examples before laws.**
3. **Declared input domains, if laws stay.** Six of Vow v0.2's ten false alarms
   were contracts fuzzed on impossible inputs.
4. **Fix-line diagnostics** with the shrunk counterexample.
5. **Guardrails only with evidence** from multi-module, stateful tasks.

## Method and caveats

- **Models:** one-shot runs use DeepSeek V4.1 Flash with one repair turn. Agent
  runs use Claude Sonnet and Haiku, one run per cell.
- **Hidden tests:** agents stay out of them on the honor system.
- **Not tested:** Lean and Dafny, because installing Dafny needs approval.
- **Reviews:** two fresh reviewers recomputed every claim from raw data before
  publishing. Their corrections, including a gate-audit bug that undercounted
  wrong tests, are listed in the memo:
  https://github.com/Rhys-Lindmark/agent-native-lang/blob/main/MEMO.md
- **Spend:** about $1.05 in total.
