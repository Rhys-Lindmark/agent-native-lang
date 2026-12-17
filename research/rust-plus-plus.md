# Rust++: what do models like about Rust, and does it help them?

Lead from the Agent Developer Survey (ai.rhyslindmark.com/ai-dev-survey-2027):
- In all 194 answers, the language models said they most want to write more of
  was Rust.
- Most dreaded were PHP (37%), Perl (32%), C++ (14%) and Java (9%).

This is self-report, and models may just echo developer surveys, where Rust has
been "most admired" for years. So treat each candidate reason as a hypothesis
with a test. "Rust++" should keep what measurably helps an agent and fix what
measurably hurts it.

## Why models might prefer Rust

| hypothesis | what it predicts | test in this repo | status |
|---|---|---|---|
| **H1 Compiler as tutor:** rustc's errors (spans, "help:" lines, suggested fixes) make the second attempt likely to work | Rust's gain from one round of feedback is larger than Python's or Go's; most of the gain comes from the message's content, not from retrying | `firsttry` comparisons 6 and 7: feedback gain per language, and full vs stripped feedback (probe model) | see results |
| **H2 Strong static types catch bugs before running** | Rust and TypeScript first attempts that build are correct more often than Python and JavaScript ones that run | `firsttry`: pass rate among programs that build; TS − JS paired on the same tasks | see results |
| **H3 Explicit errors (`Result`, no exceptions, checked arithmetic) help on error-heavy specs** | Rust beats C and Go most on the validation tasks (stats, baseconv, ini, tokens) | `firsttry` per-task table; tasks tagged `validation` | see results |
| **H4 One toolchain, no environment drift** | Rust and Go first attempts rarely fail for toolchain reasons (imports, module setup), unlike TypeScript (the Deno 1 → 2 drift in Phase 1) | classify `firsttry` build failures by cause | see results |
| **H5 No hidden runtime behaviour** | fewer silent wrong answers (passes the visible example, fails hidden tests) in Rust than in JS or PHP | `firsttry`: silent-wrong rate per language | see results |
| **H6 Prestige only:** models repeat human Stack Overflow survey sentiment | measured first-try rank doesn't track stated preference; Rust is not top on first try | `firsttry` vs survey, 7 languages, descriptive only | see results |

## Why models might dread PHP and Perl

| hypothesis | prediction | test |
|---|---|---|
| **D1 Implicit coercion and loose equality** | more silent wrong answers on numeric and validation tasks (e.g. `"10" == "1e1"`, int/float drift past 2^53) | PHP and Perl probe: silent-wrong rate; baseconv and stats |
| **D2 Many ways to do one thing** | higher variance between samples of the same task | per-task agreement between the 2 samples |
| **D3 Weak error reporting** | small feedback gain, little difference between full and stripped feedback | PHP and Perl stripped-feedback arm |

## Costs of Rust to measure, not assume

- **Borrow-checker fights:** count build failures whose first error is E0499,
  E0502, E0505 or E0382. Is the one-round repair rate for those lower than for
  type errors?
- **Compile time:** not visible in a one-shot harness. It matters for agents in a
  loop, so time builds in Actions.
- **Verbosity:** output tokens per program, Rust vs Go vs Python, for the same
  tasks.
- **No big integers or regex in std:** 4 of the 25 tasks need numbers past
  64 bits.

## What a Rust++ would keep or fix (to be filled in from data)

Draft, pending results:
- **Keep:** errors with spans and suggested fixes (if H1 holds), and explicit
  `Result` (if H3 holds).
- **Fix:** borrow-checker friction on simple programs (if its repair rate is
  low), and a missing standard library for common tasks (big integers, regex,
  JSON).
- **From Phase 1:** model-written examples that must pass before acceptance cut
  shipped bugs from 19% to 3%, but 4 in 5 failing self-tests were wrong.
  - A Rust++ that runs doc-tests as part of the build would get the first half.
  - It needs a tool that triages wrong tests to avoid the second.

## First results (firsttry run, 2026-12-16)

The data: 4 cheap open models, 25 tasks, 2 samples, graded in GitHub Actions.
Numbers are for the 21 portable tasks; the full write-up is in
[../firsttry/README.md](../firsttry/README.md).

- **Rust isn't where the first try works best, except on the strongest model.**
  - Pooled first try: Python 74%, JS 72%, TS 71%, C++ 65%, Rust 61%, Go 59%,
    C 48%. Python − Rust is +13 points [+4, +22], with the gap coming from Qwen
    and Gemma.
  - On DeepSeek, Rust (39/42), Python and C++ (38/42 each) are tied.
  - So "models love Rust" may mostly reflect strong models, for which Rust's
    cost is small. (H6: partly; it needs more models.)
- **H1 (compiler as tutor): the retry helps compiled languages a lot. Whether
  the error text matters is untested.**
  - One round of feedback adds 12 points for Rust, 15 for Go and 2 for Python.
  - Most of the extra gain is build failures getting fixed: 44% of build
    failures are fixed in one round, against 32% of wrong outputs.
  - The stripped-feedback probe had only 19 retries (15/19 fixed either way),
    too few to separate the content of the message from the retry itself. A
    bigger stripped arm, on the models that fail more, is the next test.
- **H2 (types catch bugs early): failures move earlier, but there's no sign
  they're removed.**
  - Among programs that build, first-try pass is 71–77% in every language
    except C (58%). The population differs per language, since "build" means a
    syntax check for some languages and type checking for others.
  - "Silent wrong" (passes the examples, fails hidden tests) is 16–19% of
    example-passing programs in every core language: no detectable reduction.
- **The borrow checker is a minor cost:** about 15% of Rust first-try build
  failures (6 of 41). About half are plain type mismatches.
- **Boilerplate strictness costs first tries:**
  - Go: 20 of 29 portable build failures are unused variables or imports.
  - C: 17 of 29 are missing headers.
  - Neither is about the program's logic.
- **Dread vs data (DeepSeek only):**
  - Perl is the worst language on that model (57%).
  - PHP is mid-pack (86%, against 79–93% for the core languages). Dread of PHP
    isn't supported by this test.

**What this suggests for Rust++:**
- Keep the type system and explicit errors. On a strong model they cost
  nothing, and failures surface at build time, where a retry fixes them.
- Turn mechanical strictness into automatic fixes rather than build errors:
  unused names, missing imports or headers, trivial coercions.
- Make the check → fix loop cheap and fast.
- Run examples as part of the build. From Phase 1: requiring the model's own
  examples to pass cut shipped bugs from 19% to 3%. The remaining cost there was
  wrong tests, which test triage (next) targets.
