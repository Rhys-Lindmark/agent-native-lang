# What makes a language agent-native? An eval, a prototype, and what the data says

Rhys Lindmark's DevRel research, Head of Language track. Date: 2026-12-16.

Raw data, harness and prototype are all in this repo. The one-shot, agent,
mutation and gate-audit tables are generated from raw files by
`python3 eval/report.py` (output: [eval/results/summary.md](eval/results/summary.md)).
A few other figures (repair rates, error buckets) come from one-off scripts and
are marked where they appear. Before publishing, two fresh reviewers recomputed
the claims from the raw data. Their corrections are folded in, and section 6
lists them.

## The short answer

On these tasks, what made code more correct was not a new language. It was
**making the program pass tests the model wrote itself before it is accepted**,
in a language the model already writes well. The catch: **the cheap model's own
tests are wrong about four times out of five when they fail**, so that gate
costs first-try passes. A new syntax mostly cost passes too, and properties
(laws) did not beat plain asserts.

What the data says, strongest first:

1. **Model-written tests that must pass cut shipped bugs from about 19% to 3%.** Take
   the same Python solutions and the same injected bugs. With the model's own
   asserts as a gate, 13 of 506 bugs ship (3%). With the asserts removed, 97
   of 506 ship (19%). Across languages the pattern holds:
   - Python with asserts: 2%.
   - Vow programs that happen to contain examples: 2%.
   - Vow programs with none: 20%.
   - Python, TypeScript and Rust: 16–21%, not distinguishable from each other.

   These rates are measured on solutions whose tests were already right.
2. **When those tests fail, they are usually wrong.** Of 56 first attempts that
   failed their own Python asserts, **44 had correct code** and a wrong test
   (79%). In Vow, when the model was asked for examples and laws, it was 44 of
   54. So the gate lowers first-try passes (Python 92% → 64%). After one repair
   turn the gap mostly closes (93% vs 88%, not significant at n = 170).
3. **Properties did not beat plain examples.** Asked to write examples and laws
   in Vow, the model wrote a median of 21 examples and 5 laws per program:
   - First try fell to 15%, and to 0 of 30 on the newest held-out tasks.
   - 7% of injected bugs still shipped, against 2% for Python asserts.
   - Of the 11 real bugs that Vow self-checks caught (v0.2 and the laws run), 8
     were caught by a plain `example`. The other 3 were law or contract failures
     on programs that also failed hidden tests, and none of the 3 was shown to
     point at the actual bug.
4. **Unfamiliar syntax costs first-try passes, and accepting what the model
   writes buys much of it back.** Vow went from 25% to 39% to 61% first try over
   three versions. Each version accepted what the model kept writing (`;`,
   `&&`, tuples, reassignable `let`) and documented it.
   - About 20 of the 37 points came from the compiler change alone: re-checking
     the old programs under the new compiler.
   - On 3 tasks written before v0.2 existed, it rose from 8 of 30 to 17 of 30.
     Most of that came from one task. Python scored 29 of 30.
5. **Vow's guardrails were cheap, and their benefit is unmeasured.** Marking
   mutated parameters `var`, no `%` on Int, and no printing from pure functions
   were the first error in 17 of v0.2's 55 failed checks. Removing them would
   have turned only 6 of those into first-try passes.
6. **Strong agents with a checker loop saturate, whatever the language.**
   - Claude Sonnet and Haiku passed 40 of 42 cells (one run each), using the
     checker as their only compiler.
   - That includes Vow, which they had never seen, from a 2.6k-token reference.
   - For them the cost of a new language was 6–11k extra tokens, not correctness.
7. **A moving ecosystem costs like a new language.** About 31 of TypeScript's
   39 first-try compile failures used Deno 1 stdin APIs that Deno 2 removed.

So, by this data, an **agent-native language** is one that:
- the model already writes fluently;
- requires examples to pass before code is accepted;
- gives errors that say how to fix them;
- and, the missing piece, **helps the agent tell a wrong test from wrong
  code**.

Section 7 has what to build next.

---

## 1. Frame

Rhys's thesis diagram puts the language designer at the bottom of a stack
(language designer → library maintainer → framework author → product
engineer). Every layer above inherits whatever the bottom layer guarantees.
Agents now work at all four layers at once, so the question is: which
properties at the bottom make the layers above cheaper to get right when a model
writes the code?

Inputs read first:
- **Truss:** contracts, providers, shipped proofs. No LLM evidence yet.
- **theorem.dev:** generic "simple theorems" such as no-crash and round-trip,
  plus proving zlib without a rewrite.
- **The PyTorch "reference language" devlog:** keep Python as the reference and
  check generated code against it.
- **ai.rhyslindmark.com/lean-speed.**

A survey of about 4,750 words, organized by mechanism, is in
[research/prior-art.md](research/prior-art.md). The points that matter here:

- **Verifier automation dominates.** On one benchmark, off-the-shelf LLMs
  verified 82% of Dafny tasks, 44% of Verus and 27% of Lean
  ([arXiv 2509.22908](https://arxiv.org/abs/2509.22908)).
- **Docs in context recover most of the training-data tax for small, regular
  languages.** Cangjie goes from 3–8% to 63–74% with docs and a tool loop
  ([arXiv 2602.06976](https://arxiv.org/abs/2602.06976)). Vera scores 98.7%
  with one skill file, on a benchmark where models are near the ceiling
  ([VeraBench](https://github.com/aallan/vera-bench)).
- **Semantics lag syntax.** Fine-tuning teaches a new syntax but not semantic
  competence ([arXiv 2605.15607](https://arxiv.org/abs/2605.15607)).
- **Model-written specs are weak.** LLM-written postconditions caught only 9–12%
  of Defects4J bugs ([arXiv 2310.01831](https://arxiv.org/abs/2310.01831)).
  Our false-alarm rates point the same way.
- **Verification is reaching existing languages' binaries**
  ([Anthropic](https://www.anthropic.com/research/formal-verification)). That
  is the strongest argument that the language matters less.

### The adversarial case: agents will keep writing Python and TypeScript

The survey's steelman (section 11) has five parts:
- incumbents are good enough;
- gradual typing took the cheap win;
- the data moat compounds;
- verification is reaching binaries;
- specs are expensive and often wrong.

**Our data supports all five on these tasks.**
- Python was the best first-try language for a cheap model overall and on three of four task sets (Rust led on held-out 1).
- A deliberately small new language started 70 points behind Python and closed
  to 40 behind on unseen tasks (after one repair: 50 → 27 points behind).
- The one thing it was built to do better, catching bugs before they ship, came
  from model-written examples. Python asserts did that as well.
- Specs written by the model were wrong more often than right when they fired.

The steelman is weakest where this harness is blind: effects and blast radius in
multi-module code.

## 2. Criteria and how we measured them

| criterion | measurement here | result |
|---|---|---|
| First-try pass | DeepSeek V4.1 Flash, one shot, full hidden-test pass, n = 10 per task, 17 tasks | py 92%, rs 81%, ts 68%, Vow v0.2 61% |
| After one repair | one turn with the checker's output | py 93%, ts 92%, rs 90%, py+asserts 88%, Vow v0.2 80% |
| Spec in context | prompt tokens per call; reference size | Vow's whole reference adds ~2.6k tokens (7.9k chars) |
| Actionable errors* | first-try static failures fixed to a full pass in one repair | ts 31/39 (mostly stdin fixes), rs 11/15, Vow v0.2 30/55, py+asserts 38/56 |
| Cost to verify | false alarms among first attempts that failed their own checks | py+asserts 44/56, Vow v0.2 10/11, Vow v0.2+laws 44/54 |
| Bugs that ship | injected bugs caught only by hidden tests | own tests: 2–3%; py, ts, rs: 16–21%; Vow+laws 7% |
| Silent wrong | passed every visible check, failed hidden tests | 3–9% for py, ts, rs, py+asserts (differences not significant) |
| Ecosystem stability* | compile failures from changed APIs | ~31 of 39 TypeScript failures |
| Blast radius | not measurable with single-file tasks | design bet only |
| Determinism | every run and property search is seeded | n/a |

\* from one-off scripts, not report.py.

## 3. The harness

- **17 tasks.** Each is a stdin→stdout program with a Python reference solution
  and a seeded hidden-case generator that favors edge cases.
  - 8 "dev" tasks: intervals, ledger, lru, toposort, calc, rle, bigsum, wordfreq.
  - 3 "hard" tasks: jsonfmt, dates, stackvm.
  - Held-out 1 (inventory, roman, csvsum), written after Vow v0 froze.
  - Held-out 2 (semver, wrap, paths), committed (4d0f91d) after Vow v0.1 was
    scored and before any v0.2 change. A reviewer checked the ordering:
    nothing in `vow/` changed between the v0.1 tag and that commit, and the v0.1
    held-out-2 runs reproduce 30/30 with the v0.1 compiler.
- **Languages:** Python 3.12, TypeScript on Deno 2 (`deno check` strict), Rust
  2024 (`rustc`, overflow checks on), and Vow. Lean and Dafny were planned but
  excluded, because downloading the Dafny release was blocked here and needs
  Rhys's approval.
- **One-shot runs:** DeepSeek V4.1 Flash on OpenRouter, reasoning off,
  temperature 0.7, one repair turn showing the checker output. Every Vow
  version used the same model, settings and harness; only the reference doc
  changed. The model sees the spec and the visible example (one per task, two
  for three tasks), and hidden cases grade it. "Python + asserts" is plain
  Python, with the prompt also asking for a `selftest()` of asserts that the
  checker runs first.
- **Agent runs:** Claude Sonnet and Haiku subagents, one run per cell. The
  agent's only way to compile or run is `eval/check.py`. Hidden tests sit
  outside the workspace; staying out of them is on the honor system.
- **Mutation analysis:** small semantic mutants (a flipped comparison, an off by
  one, a swapped `and`/`or`, a changed constant) of solutions that pass every
  hidden test. Each mutant is scored by the first stage that catches it, and
  mutants never touch the solution's own tests or contracts. Caveats:
  - In Rust, 27 of 29 compile-time catches are swapped tuple indices.
  - Mutants cluster within about 33 solutions per language, so a gap of a few
    points means little.
- **Gate audit:** when a first attempt fails its own checks, run it on the
  hidden tests with those checks removed (every `selftest()` call, or Vow's
  examples, laws and runtime contracts). If it then passes everything, the
  check was a false alarm.

Total OpenRouter spend: about $1.05 of the $2 budget (the spend column in
summary.md), plus a few cents on discarded runs. Claude agent runs ran on the
subscription.

## 4. Results

### First try and after one repair (DeepSeek, 10 samples per task)

| language | first try, all 17 tasks | first try, held-out 2 | after repair, all | silent wrong |
|---|---|---|---|---|
| Python | 157/170 (92%) | 29/30 | 158/170 (93%) | 10/167 (6%) |
| TypeScript | 116/170 (68%) | 23/30 | 157/170 (92%) | 5/121 (4%) |
| Rust | 138/170 (81%) | 28/30 | 153/170 (90%) | 13/151 (9%) |
| Python + model-written asserts | 109/170 (64%) | 18/30 | 149/170 (88%) | 3/112 (3%) |
| Vow v0 (11 tasks only) | 27/110 (25%) | n/a | 49/110 (45%) | 0/27 |
| Vow v0.1 | 67/170 (39%) | 8/30 | 103/170 (61%) | 10/77 (13%) |
| Vow v0.2 | 104/170 (61%) | 17/30 | 136/170 (80%) | 6/110 (5%) |
| Vow v0.2, asked for examples and laws | 26/170 (15%) | 0/30 | 80/170 (47%) | 0/26 |

On the 11 tasks Vow v0 ran, first try went 25% → 40% → 65% across v0, v0.1 and
v0.2. Held-out 2 by task, v0.1 → v0.2 first try: semver 5 → 7, wrap 3 → 9,
paths 0 → 1. With 3 tasks and correlated samples, treat that gain as
suggestive. Per-task tables with confidence intervals are in
[eval/results/summary.md](eval/results/summary.md).

### Bugs that ship

Eleven tasks every language has; up to 3 passing solutions per task and
language, up to 15 mutants each.

| toolchain | injected bugs | caught before examples run | caught by the visible example | ship |
|---|---|---|---|---|
| Python | 386 | 0% | 84% | 16% (13–20) |
| TypeScript | 393 | 16% | 64% | 19% (16–24) |
| Rust | 340 | 9% | 70% | 21% (17–26) |
| Python + asserts | 407 | 84% | 14% | **2% (1–4)** |
| Vow, programs with examples or laws | 183 | 74% | 24% | **2% (1–5)** |
| Vow, programs with none | 224 | 5% | 75% | 20% (15–26) |
| Vow v0.2, asked for examples and laws | 404 | 81% | 11% | 7% (5–10) |

The "Vow" rows split the v0, v0.1 and agent solutions by whether they happen to
contain any example or law (most v0.1 files don't: 110 of 170). Vow's types
alone caught 5% of injected bugs at compile time, less than TypeScript's 16%.
Its catches come from model-written examples.

The paired version is the cleanest comparison: same solutions, same mutants,
with and without the model's asserts, on the 14 tasks the Python + asserts
mutation run covers (held-out 2 was added later).

| gate | bugs | ship |
|---|---|---|
| model's asserts must pass | 506 | 13 (3%, 2–4) |
| same code, asserts removed | 506 | 97 (19%, 16–23) |

Of the asserts' real catches, about four in five would also have been caught by
the visible example. The rest are new. The asserts are a median of 28 per
program, and most copy the visible example. So this is roughly 28 model-written
tests against one human-written one. It is not a claim about running them "at
compile time" rather than in a test step.

### When the agent's own checks fail: real bug or wrong test?

| run | first attempts failing own checks | real bug | wrong test, code was right |
|---|---|---|---|
| Python + asserts | 56 | 12 | **44** |
| Vow v0.2 | 11 | 1 | 10 |
| Vow v0.2, asked for examples and laws | 54 | 10 | **44** |

Vow v0.2's 10 false alarms break down as follows:
- 6 are contract checks on inputs the task can never produce (e.g.
  `parse_pair("")`).
- 3 are wrong examples or laws.
- 1 is a law whose `requires` no generated input satisfied.

Typical wrong tests in the laws run:
- An example's expected value is miscomputed, e.g. `max_prefix([5, -10, 20]) == 20`
  when the answer is 15.
- A law is fuzzed with strings the input format never contains.

### Agents with a checker loop

| model | Python | TypeScript | Rust | Vow |
|---|---|---|---|---|
| Sonnet (hard tasks + calc, ledger) | 5/5 | 5/5 | 5/5 | 3/3 |
| Haiku (hard + held-out 1) | 6/6 | 6/6 | 5/6 | 5/6 |
| median tokens (Haiku) | 74k | 77k | 78k | 85k |

Both Haiku misses are on csvsum:
- The Rust run treated a header with no records as valid, which is arguably a
  spec ambiguity.
- The Vow run rejected a group column equal to the value column, which the spec
  allows. That one is a model error.

## 5. Phase 2: Vow, the prototype

Vow is a small, statically typed language built from what Phase 1's prior art
said should help an agent:
- unification type inference, with effects (`io`) in signatures;
- `var` on any parameter a function mutates;
- exact integers, with no `/` or `%` on Int (`quot`, `rem`, `fdiv`, `fmod`);
- `requires`/`ensures` contracts;
- `example` lines;
- `law`s checked by seeded property-based search with shrinking;
- `refines` to check a fast function against a slow one;
- diagnostics with a code, a location and a `fix:` line.

It compiles to JavaScript and runs on Deno. The whole reference,
[vow/LANG.md](vow/LANG.md), is 7.9k characters, about 2.6k prompt tokens. The
compiler is about 2,100 lines of TypeScript plus a 217-line runtime.

**v0 → v0.1 → v0.2 was driven by failure analysis.** Each step accepted the
model's most common rejected forms and documented them in LANG.md.
- **v0.1:** semicolons, `&&`/`!`, inline record types, hex literals, `\u` escapes.
- **v0.2:** tuples, type aliases, block expressions, map literals, nested
  functions, `loop`, statements after `}` on one line, lines starting with an
  operator, and reassignable `let`.

The v0.2 doc rewrite included a tuple sort-key example that matches the
wordfreq task. wordfreq went from 1 to 9 of 10.

A reviewer separated the effects. Re-checking the 170 v0.1 programs under the
v0.2 compiler, with no new sampling, gives 87 of 170, against 104 for real v0.2
runs. So about half the gain is the compiler accepting more, and the rest is
the doc and new samples. v0.2 did not weaken checking: silent wrong fell from
13% to 5%, and 20 of the 27 v0.1 programs it newly accepts pass every hidden
test.

**What v0.2 still rejects** (55 first-try failed checks):
- **Guardrails, 17:** 11 mutate a parameter not marked `var`, 5 use `%`, and 1
  prints from a pure function. Removing the guardrails turns 6 of these into
  first-try passes (from the Phase 2 reviewer's rebuild of the compiler with
  guardrails off, a one-off script that is not in report.py).
- **Self-checks, 11:** 10 of them false alarms (above).
- **Forms Vow doesn't support yet:** nested patterns such as `Some(Op(o))`,
  tuple patterns in `match`, and `var` as a field name.
- **The rest:** ordinary type and name errors.

The laws run surfaced one more design gap. Models write `return` inside a law's
block body. Vow rejects that without a `fix:` line (12 failures).

## 6. What we got wrong along the way (and fixed)

These are listed so a reader can judge the harness.

- **calc spec:** calc scored 0/30 in every language until its spec was reworded
  to say "check the whole line's syntax before evaluating anything".
- **Rust generics:** the mutator changed Rust generic brackets and counted the
  compile errors as catches. Brackets are now masked, and the baseline was
  rerun.
- **Vow tests mutated:** the mutator mutated Vow's own examples and laws. Tests
  and contracts are now masked for Vow and for Python + asserts.
- **Relative path:** the Python + asserts checker first ran with a relative
  path. That run was discarded and redone.
- **Gate audit, found by the Phase 1 reviewer:** about a third of the Python
  files call `selftest()` from `__main__`, so the audit's "checks skipped" run
  still ran the failing assert. The first draft said 23 of 45 false alarms; the
  corrected audit says 44 of 56. Vow's runtime contracts had the same issue and
  are now stripped too (`vow build --no-contracts`).
- **Phase 2 reviewer, two claims wrong as first written:**
  - The draft said guardrails were "about a third of the remaining first-try
    gap". They are 6 of 66 first-try failures.
  - The draft said Vow's mutation row "mostly measures types". Its catches come
    from examples.

  The reviewer also showed the v0.2 gain was not "purely" compiler changes.
- **Paired ablation:** the Phase 1 reviewer proposed it and wrote the first
  version. `eval/ablate_selftest.py` reproduces it: 589 of 589 classifications
  match.

## 7. What to build next

The data does not support shipping Vow as a new language. It supports a
narrower claim: **for a cheap model, make the program pass its own examples
before acceptance, in a language the model writes well, and invest in telling
wrong tests from wrong code.**

1. **Test triage as a first-class tool.** When a model's own check fails, the
   check is wrong four times in five.
   - Show the failing example next to the spec text it came from.
   - Make the repair turn decide explicitly between "fix the code" and "fix the
     test".
   - Measure false alarms as hard as catches.
2. **Examples before laws.** Most real catches in the Vow audits (8 of 11) came
   from plain examples. Asking for laws doubled the output and cut the first-try pass rate
   from 61% to 15% for a cheap model.
   - Keep them for stronger models, or for `refines` against a reference
     implementation, which the PyTorch devlog points toward.
3. **Declared input domains, if laws stay.** Six of Vow v0.2's ten false alarms
   were contracts fuzzed outside the task's domain. Generators should come from
   types plus `requires`, and run only inside the declared domain.
4. **Fix-line diagnostics** for compile errors and check failures, with the
   shrunk counterexample.
5. **Guardrails only with evidence.** Effects and `var` parameters need
   multi-module, stateful tasks before they earn their cost.

The next experiments, in order:
- **Triage.** Rerun Python + asserts with a repair prompt that has to classify
  each failure as a wrong test or a wrong code.
- **Python + laws.** Hypothesis-style laws with declared domains, measuring
  catches and false alarms against Python + asserts.
- **A stronger model.** Run Sonnet one-shot (not agentic) on the same harness,
  to see whether false alarms are a cheap-model effect.
- **Blast-radius tasks** for effects and `var`.
- **Lean or Dafny**, once Rhys approves the download.
