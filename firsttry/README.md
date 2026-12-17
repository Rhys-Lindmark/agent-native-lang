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
