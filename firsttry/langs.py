"""Languages for the cross-language first-try run.

Each entry says what the model is told (`name`), how the program is checked
before running (`build`: a compiler, or a syntax check for interpreted
languages) and how it is run. Placeholders: {src} source file, {dir} its
directory, {bin} an output binary path, {tsc} the pinned TypeScript compiler, {types} its
@types folder.

Toolchains are pinned in .github/workflows/firsttry.yml. Grading happens only in
GitHub Actions, never on the laptop that generates the programs.
"""
from __future__ import annotations

LANGS: dict[str, dict] = {
    "python": {
        "interpreted": True,
        "ext": "py", "fence": "python",
        "name": "Python 3.12 (standard library only), run with `python3 solution.py`",
        "build": ["python3", "-m", "py_compile", "{src}"],
        "run": ["python3", "{src}"],
    },
    "go": {
        "ext": "go", "fence": "go",
        "name": "Go 1.25 (one file, `package main`, standard library only), built with `go build`",
        "build": ["go", "build", "-o", "{bin}", "{src}"],
        "run": ["{bin}"],
    },
    "typescript": {
        "ext": "ts", "fence": "typescript",
        "name": "TypeScript 5.9 compiled with `tsc --strict --target es2022 --module nodenext` as a CommonJS "
                "module (there is no package.json, so no top-level await; Node 22 type definitions from @types/node "
                "are available; no other npm packages), then run with Node 22",
        "build": ["{tsc}", "--strict", "--target", "es2022", "--module", "nodenext", "--types", "node",
                  "--typeRoots", "{types}", "--skipLibCheck", "--outDir", "{dir}/out", "{src}"],
        "run": ["node", "{dir}/out/solution.js"],
    },
    "javascript": {
        "interpreted": True,
        "ext": "js", "fence": "javascript",
        "name": "JavaScript run with Node 22 as a CommonJS script (`node solution.js`; no npm packages)",
        "build": ["node", "--check", "{src}"],
        "run": ["node", "{src}"],
    },
    "rust": {
        "ext": "rs", "fence": "rust",
        "name": "Rust (edition 2021, one file compiled with `rustc --edition 2021 -O`, standard library only, "
                "no crates)",
        "build": ["rustc", "--edition", "2021", "-O", "-o", "{bin}", "{src}"],
        "run": ["{bin}"],
    },
    "c": {
        "ext": "c", "fence": "c",
        "name": "C17 with GNU extensions, compiled with `gcc -std=gnu17 -O2 -Werror=implicit-function-declaration -Werror=int-conversion solution.c -lm` (standard library and POSIX only)",
        "build": ["gcc", "-std=gnu17", "-O2", "-Werror=implicit-function-declaration", "-Werror=int-conversion",
                  "-o", "{bin}", "{src}", "-lm"],
        "run": ["{bin}"],
    },
    "cpp": {
        "ext": "cpp", "fence": "cpp",
        "name": "C++20 compiled with `g++ -std=c++20 -O2` (standard library only)",
        "build": ["g++", "-std=c++20", "-O2", "-o", "{bin}", "{src}"],
        "run": ["{bin}"],
    },
    # "Most dreaded" languages in the model survey: run on one model only, as a probe.
    "php": {
        "interpreted": True,
        "ext": "php", "fence": "php",
        "name": "PHP 8.3 CLI script run with `php solution.php` (no Composer packages)",
        "build": ["php", "-l", "{src}"],
        "run": ["php", "{src}"],
    },
    "perl": {
        "interpreted": True,
        "ext": "pl", "fence": "perl",
        "name": "Perl 5 script run with `perl solution.pl` (core modules only)",
        "build": ["perl", "-c", "{src}"],
        "run": ["perl", "{src}"],
    },
    # Verification-oriented languages (chief-of-staff request, 2026-12-16).
    "dafny": {
        "ext": "dfy", "fence": "dafny",
        "name": "Dafny 4.11, one file built with `dafny build --target:cs --standard-libraries solution.dfy` "
                "(the build runs the verifier, so the program must verify: loops need invariants and "
                "termination measures, array and sequence indexing must be proven in bounds). Dafny has no "
                "stdin API: read all of standard input with `Std.FileIO.ReadBytesFromFile(\"/dev/stdin\")`, "
                "which returns a `Std.Wrappers.Result<seq<bv8>, string>`, and write output with `print`",
        "build": ["dafny", "build", "--target:cs", "--standard-libraries", "--output", "{dir}/out/solution", "{src}"],
        "run": ["dotnet", "{dir}/out/solution.dll"],
        "build_timeout": 300,
    },
    "lean": {
        "ext": "lean", "fence": "lean",
        "name": "Lean 4.36 (core and Std only, no Mathlib or Lake packages), one file with `def main : IO Unit` "
                "compiled to a native binary with `lean -c solution.c solution.lean && leanc solution.c`",
        "build": ["bash", "-c", "lean -c {dir}/solution.c {src} && leanc {dir}/solution.c -o {bin}"],
        "run": ["{bin}"],
        "build_timeout": 180,
    },
}

CORE = ["python", "go", "typescript", "javascript", "rust", "c", "cpp"]
DREADED = ["php", "perl"]
VERIFIED = ["dafny", "lean"]

# Tasks whose numbers can exceed 64 bits, where C, C++ and Rust have no big integers
# in their standard library (Go has math/big, JS has BigInt, Python has int): bigsum
# and stackvm need them in the hidden cases; calc's spec demands any size (its hidden
# values stay under 2^32); semver allows 30-digit numbers (comparable as strings, but
# natural integer parsing fails). Results are reported for all 25 tasks and for the
# 21 portable ones.
# Tasks where a deep recursive solution hits a recursion limit in Python/Node only
# (unionfind's 100k chain, paths' 3,000-node chain): kept, reported per task.
RECURSION_TRAP = {"unionfind", "paths"}
NEEDS_BIGINT = {"bigsum", "calc", "stackvm", "semver"}

TASKS = ["intervals", "ledger", "lru", "toposort", "calc", "rle", "bigsum", "wordfreq", "jsonfmt", "dates",
         "stackvm", "inventory", "roman", "csvsum", "semver", "wrap", "paths",
         "stats", "brackets", "grid", "ini", "tokens", "sched", "unionfind", "baseconv"]
