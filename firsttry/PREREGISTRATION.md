# firsttry pre-registration

Written and committed 2026-12-16, before any model was asked for a program.
The commit that adds this file is the commitment.

## Question

For cheap open-weight models, which languages give a program that works on the
first try, and how much does one round of compiler or test feedback help?
Results will be compared with what models *say* in the Agent Developer Survey
(ai.rhyslindmark.com/ai-dev-survey-2027). There, every one of 194 answers named
Rust as the language they most want to write more of, and models rated Python
"works first try" most often.

## Fixed before the run

- **Tasks:** the 25 tasks in `firsttry/langs.py` `TASKS`. Cases are in
  `eval/cases/`, hash `eff10e5fd8c86afa` (sha256 over every file's sha256,
  sorted by path). Rebuild them with `python3 eval/tasks.py`.
- **Portable set:** every task except `NEEDS_BIGINT` = bigsum, calc, stackvm
  and semver (21 tasks).
- **Languages:** Python, Go, TypeScript, JavaScript, Rust, C and C++ for all
  four models. PHP and Perl for the probe model (DeepSeek) only.
- **Models:** see `firsttry/gen.py` `MODELS`; reasoning off, temperature 0.7,
  max 8,000 output tokens, 2 samples per (model, task, language).
- **Prompt and grader:** `firsttry/gen.py` `prompt()` and `firsttry/grade.py`
  as committed with this file. They were changed after a fresh fairness review:
  exit status, C flags, TypeScript module kind, the baseconv and tokens specs,
  and feedback truncation.

## Metrics

- **Primary:** first-try pass on the portable set, per language, pooled over the
  four models. A pass means the visible examples and every hidden test pass.
  This is stricter than the survey's "works".
- **Secondary:**
  - pass after at most one round of feedback;
  - build rate, which means different things per language (a syntax check for
    interpreted languages, the type checker for TypeScript, the borrow checker
    for Rust), so it is not charted as one comparable metric;
  - per model × language;
  - all 25 tasks.

## Comparisons

Paired on the same (model, task, sample), with 95% intervals from a bootstrap
over tasks:

1. Python − Rust, first try.
2. TypeScript − JavaScript, first try: what static types cost or buy on a first
   attempt.
3. C++ − C, first try.
4. Go − Rust, first try.
5. Python − TypeScript, first try.
6. Feedback gain (after feedback − first try) for each language. The
   "compiler as tutor" hypothesis predicts a larger gain for Rust than for
   Python.
7. Full feedback − stripped feedback, per language (probe model only). Stripped
   feedback only names the kind of failure. This isolates the information in
   the error message from the effect of simply retrying.

The survey comparison covers 7 languages, so a rank correlation there is
descriptive only.

## Exclusions

- A round-1 API error gets re-sampled until a program exists. Replies cut off
  at the token limit count as failures and are reported.
- Tasks are not dropped after the run. If a task turns out to be broken, it is
  reported with and without that task.
