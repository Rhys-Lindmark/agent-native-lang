# firsttry: first-try success by language

Which programming languages give cheap open-weight models a working program on
the first try, and how much does one round of compiler or test feedback help?

- **Results:** [results.json](results.json). Per model × language, with 95%
  Wilson intervals: build rate, first-try pass, and pass after feedback. Also
  paired comparisons with intervals from a bootstrap over tasks.
- **Pre-registration:** [PREREGISTRATION.md](PREREGISTRATION.md), committed
  before any program was generated.
- **Tasks:** the 25 stdin→stdout tasks in [../eval/tasks.py](../eval/tasks.py)
  (spec, Python reference, seeded hidden-case generator). Cases are in
  `../eval/cases/`.

## How it runs

1. `gen.py round1` asks each model for each (task, language) program twice
   (OpenRouter, reasoning off). It only makes API calls: nothing is compiled or
   run on the machine that generates.
2. Pushing `runs/` triggers [the workflow](../.github/workflows/firsttry.yml).
   - It has one GitHub Actions job per language, with pinned toolchains.
   - Each job builds every program and runs the visible examples and hidden
     tests.
   - It has read-only access and no secrets, because the programs are
     untrusted.
   - Results come back as artifacts, which are copied into `graded/`.
3. `gen.py round2` sends each program that failed to build or failed a visible
   example its feedback once:
   - the build error (head and tail) or the first failing example, never hidden
     cases;
   - for the probe model, also a stripped message that only names the kind of
     failure.

   Push again, and the workflow grades every attempt.
4. `summarize.py` writes `results.json`.

## Languages and toolchains (GitHub Actions, ubuntu-24.04)

| language | build | toolchain |
|---|---|---|
| Python | `py_compile` (syntax only) | 3.12.16 |
| Go | `go build` | 1.25.14 |
| TypeScript | `tsc --strict --target es2022 --module nodenext` (CommonJS) | TypeScript 5.9.3, Node 22.23.5 |
| JavaScript | `node --check` (syntax only) | Node 22.23.5 |
| Rust | `rustc --edition 2021 -O`, no crates | 1.100.1 |
| C | `gcc -std=gnu17 -O2 -Werror=implicit-function-declaration -Werror=int-conversion -lm` | GCC 13.3 |
| C++ | `g++ -std=c++20 -O2` | GCC 13.3 |
| PHP (probe model only) | `php -l` | 8.3.6 |
| Perl (probe model only) | `perl -c` | 5.38.2 |

A case passes when stdout matches after trimming trailing whitespace. The
prompt asks for exit status 0, and a nonzero exit is recorded but not failed.
Each hidden case has a 10 s limit; after 2 timeouts, the program's remaining
cases count as failed.

## Caveats

- **Big integers:** 4 tasks (bigsum, calc, stackvm, semver) can need numbers past
  64 bits, which C, C++ and Rust's standard libraries lack. The headline uses
  the 21 portable tasks.
- **Recursion limits:** in unionfind and paths, a deep recursive solution hits
  Python's or Node's recursion limit. Those tasks are reported per task.
- **Correlation:** programs for the same task are correlated, so the effective
  sample size is closer to 25 tasks than to the number of programs.
- **Build rate:** it means different things for different languages (a syntax
  check, a type checker, the borrow checker).
- **What "first try" means:** passing every hidden test, which is stricter than
  the survey's "works".
- **Fairness review:** a fresh reviewer checked tasks, prompts and grader before
  the run. Its fixes are listed in the pre-registration.

## Results (run 2026-12-16, $1.37 of OpenRouter spend)

**Setup:** 4 cheap open models × 7 languages × 25 tasks × 2 samples, plus PHP
and Perl on DeepSeek. That's 1,500 first attempts and 413 repair attempts.
Every number below was rebuilt from the raw graded rows by a fresh red-team
before release. Unless stated, numbers are for the 21 portable tasks
(n = 168 per language, pooled over the four models), with 95% intervals.

| language | builds | first try | after one round of feedback |
|---|---|---|---|
| Python | 99% | 74% [67–80] | 76% [69–82] |
| JavaScript | 100% | 72% [65–78] | 76% [69–82] |
| TypeScript | 92% | 71% [64–77] | 76% [69–81] |
| C++ | 89% | 65% [58–72] | 73% [65–79] |
| Rust | 80% | 61% [54–68] | 73% [66–79] |
| Go | 83% | 59% [51–66] | 74% [67–80] |
| C | 83% | 48% [40–55] | 61% [54–68] |

"Builds" is not comparable across languages: it's a syntax check for Python and
JavaScript, but type and borrow checking for TypeScript and Rust.

**Paired comparisons**, on the same model, task and sample, with intervals from
a bootstrap over tasks:

| comparison (first try) | difference |
|---|---|
| Python − Rust | +13 points [+4, +22] |
| TypeScript − JavaScript | −1 [−8, +5] |
| C++ − C | +18 [+8, +28] |
| Go − Rust | −2 [−11, +7] |
| Python − TypeScript | +4 [−5, +13] |

**One round of feedback.** The gain is Go +15 [+8, +22], C +14 [+9, +19],
Rust +12 [+8, +17], C++ +7, TypeScript +5, JavaScript +4 and Python +2.
- After that round, the six languages other than C are within 4 points of each
  other, and none of those differences is significant. C stays 11–14 points
  behind.
- Most of the extra gain in compiled languages comes from fixing build
  failures: 54 of 123 (44%) were fixed in one round, against 41 of 128 (32%)
  wrong outputs. This is a breakdown of where the gain came from, not proof of
  what caused it.
- Feedback only runs when a program failed to build or failed a visible
  example. A program that passed the examples but failed hidden tests (16–19%
  of those passing the examples, in every language) never gets a retry.

**The pooled ranking depends on which models are in the pool.** First try per
model (portable, n = 42 per cell):

| model | Python | JS | TS | C++ | Rust | Go | C |
|---|---|---|---|---|---|---|---|
| DeepSeek V4.1 Flash | 90 | 88 | 90 | 90 | 93 | 79 | 81 |
| Qwen 3.8 Flash | 88 | 83 | 86 | 57 | 67 | 62 | 31 |
| Gemma 4 31B | 83 | 83 | 83 | 79 | 64 | 64 | 60 |
| Mistral Small 2603 | 36 | 33 | 24 | 36 | 21 | 31 | 19 |

- On the strongest model the languages are nearly tied: Rust 39/42, Python and
  C++ 38/42.
- The Python − Rust gap comes from Qwen and Gemma.

**Where the failures come from:**
- **Go:** 20 of its 29 portable first-try build failures are "declared and not
  used" or "imported and not used". If those were warnings, Go's first try
  would be at most about 68%, and realistically about 65%.
- **C:** 17 of its 29 portable build failures are missing headers or macros
  (`INT_MAX`, `errno`, `free`).
- **Rust:**
  - About 15% of first-try build failures involve the borrow checker (6 of 41).
  - About half are type mismatches (E0308 or E0277).
  - Among programs that build, Rust passes as often as the rest (76%).

**Dreaded languages (DeepSeek only):**
- PHP's first try is 86%, mid-pack among DeepSeek's core languages (79–93%).
- Perl's first try is 57%, the worst of any language on that model.

**Stripped feedback:** in a small probe (19 retries, DeepSeek only), feedback
that only named the kind of failure fixed as many programs as the full error
text (15 of 19 each). That's too few to tell the two apart.

**Against the survey:** the survey asked each model to name the one language
its code most often works in on the first try, and the one it most often fails
in. Those are shares of models picking a language, not success rates, so only
the rankings compare.
- **Python:** models rank it first for working first try (66% of picks), and
  the test agrees.
- **Go:** models rank it second (16% of picks), but tested it is second-lowest
  (59%).
- **JavaScript:** 23% of models name it as where their code fails, yet it
  tests at 72%, about tied with Python. JavaScript − Go is +13 points
  (95% interval 5 to 21, paired, bootstrap over tasks), and JS ≥ Go on all four
  models. This comparison was not pre-registered.
- **C++ and C:** C++, named as failing by 60% of models, tests mid-pack (65%).
  C is lowest (48%).
- **In short:** models' self-reports get the top right (Python) and the rest
  wrong.
- **Rust:** every survey answer named it as the language models most want to
  write. It is 5th on first try, though tied for the top on the strongest
  model.

## Sensitivity and disclosures

- **Code extraction:** the pre-registered extractor grades the longest code
  block in a reply. In 14 first attempts, a later full rewrite existed (often
  Gemma's "wait, let me rewrite"). Grading the last full block instead moves no
  language by more than 1.2 points (`first_try_last_block` in results.json;
  `reextract.py`). The repair round used the original extraction.
- **Inference provider:** `provider: {sort: price}` was added after the
  pre-registration, so a model could be served by several providers. The
  spread is balanced across languages, which adds noise rather than bias.
- **Cut-off replies:** 4 first attempts and 7 repair attempts hit the 8,000
  token limit and count as failures.
- **Flaky programs:** re-grading the same programs changed 5 of 1,913 results
  (0.3%). The causes are output that depends on hash order or uninitialized
  memory, and one timeout. results.json uses the latest grading.
- **Spend:** $1.37 (round 1 $0.91, round 2 $0.46).
