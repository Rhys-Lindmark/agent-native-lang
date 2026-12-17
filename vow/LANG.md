# Vow language reference (v0.2)

Vow is a small, statically typed language for programs written by agents and
checked by machines. `vow check` type-checks the program, checks effects, then
**searches for counterexamples** to every `law`, `requires`/`ensures` and
`example` you wrote. A program compiles to JavaScript and runs on Deno/Node.

## Program shape

```
// comments start with //
type Interval = {lo: Int, hi: Int}           // record
type Tok = Num(Int) | Op(Str) | End          // tagged union
type Counts = Map[Str, Int]                  // alias

fn merge(xs: List[Interval]) -> List[Interval]
  requires all(xs, fn(i) => i.lo <= i.hi)
  ensures len(result) <= len(xs)
{
  ...
}

example merge([]) == []
law merge_idempotent(xs: List[Interval]) requires all(xs, fn(i) => i.lo <= i.hi)
  => merge(merge(xs)) == merge(xs)

fn main() io {                               // only `io` functions may do I/O
  let lines = read_lines()
  print(len(lines))
}
```

A program must define `fn main() io` with no parameters. A function can change
an argument (push to a list, set a field) only if that parameter is declared
`var` in its signature: `fn advance(var p: Parser)`. Lists, maps and records are
shared references (like Python), so the caller sees the change. A user function
may reuse a built-in's name; yours wins. Top-level items:
`type`, `fn`, `example`, `law`; a `fn` may also be declared inside another `fn`.
Blocks use `{ }`; newlines (or `;`) end statements. Indentation is free. A line
that starts with `==`, `and`, `or`, `+` etc. continues the previous line.

## Types

`Int` (exact, unbounded integer), `Bool`, `Str` (Unicode text), `List[T]`,
`Map[K, V]` (K is Int or Str; iteration is in insertion order), `Opt[T]`
(values `Some(x)` / `None`), tuples `(Int, Str)` (values `(1, "a")`, elements
`t.0`, `t.1`; unpack with `let (a, b) = t` or `for (k, v) in pairs`), records
and unions declared with `type`, and inline record types like
`List[{lo: Int, hi: Int}]`. Function parameters and results need types; locals are inferred.
An empty literal needs a type from context: `let xs: List[Int] = []`,
`let m: Map[Str, Int] = {}`. Map literal: `{"a": 1, "b": 2}`. There is no null, no implicit conversion and no
floating point.

## Statements

```
let n = 0                // local binding (`var n = 0` is the same)
n = n + 1                // assignment (also xs[i] = v, m[k] = v, r.f = v)
let (q, r) = (7, 2)      // unpack a tuple; `let _ = e` discards
if c { ... } else if d { ... } else { ... }
while c { ... }          // loop { ... } is while true
for x in xs { ... }      // List (elements), Map (keys), Str (characters)
for i in range(a, b) { ... }   // a, a+1, ..., b-1
break  continue  return e
match e { Some(x) => ..., None => ... }    // must cover every case; `_` matches all
```

`if` and `match` are also expressions when every branch is an expression:
`let s = if x > 0 { "pos" } else { "neg" }`. A block `{ stmts; e }` is an
expression whose value is its last line.

## Expressions and operators

Precedence, low to high: `or` (also `||`), `and` (`&&`), `not` (`!`), comparisons `== != < <= > >=`,
`+ -`, `*`, unary `-`, call/index/field. `+` adds Ints, joins Strs and joins
Lists. `==` compares structurally (lists, maps, records, unions).
`<` etc. work on Int, Str (by Unicode code point) and tuples (left to right).

**There is no `/` or `%` on Int**: write `quot(a, b)` (truncates toward zero) and
`rem(a, b)` (sign of a), or `fdiv(a, b)` (floors) and `fmod(a, b)` (sign of b).
Division by zero is a run-time error.

Lambdas: `fn(x) => expr` or `fn(x: Int) -> Int => expr`, or with a block body
`fn(x) => { ...; return e }`. Records: `{lo: 1, hi: 2}`, field `r.lo`.
Unions: `Num(3)`, `End`. Integer literals may be hex: `0xFF`.
String escapes: `\n \t \r \\ \" \0 \uXXXX \u{1F600}`. Index `xs[i]` (0-based; out of range is a run-time
error), `m[k]` (missing key is a run-time error; use `get`).

## Built-in functions

Pure (callable anywhere):

| | |
|---|---|
| `len(x)` | length of List, Str, Map |
| `str(x)` | Int/Bool/Str to text |
| `parse_int(s) -> Opt[Int]` | decimal integer with optional leading `-`, else None |
| `chars(s) -> List[Str]` | characters (code points) |
| `split(s, sep) -> List[Str]`, `words(s) -> List[Str]` | split on sep / on runs of whitespace |
| `join(xs, sep) -> Str`, `trim(s)`, `lower(s)`, `upper(s)` | |
| `slice(x, a, b)` | sub-list or substring [a, b) |
| `starts_with(s, p)`, `ends_with(s, p)`, `find(s, p) -> Int` (-1 if absent) | |
| `ord(c) -> Int`, `chr(n) -> Str` | code point conversions |
| `repeat(s, n) -> Str` | |
| `push(xs, v)` | append to a List in place |
| `pop(xs) -> T` | remove and return the last element (error if empty) |
| `insert(xs, i, v)`, `remove_at(xs, i) -> T` | in place |
| `has(m, k)`, `get(m, k) -> Opt[V]`, `get_or(m, k, d)`, `keys(m) -> List[K]`, `values(m)`, `delete(m, k)` | Map |
| `sort(xs)` | sorted copy (Int or Str elements) |
| `sort_by(xs, key)` | stable sorted copy by `key(x)`; key may return Int, Str or a tuple of them, e.g. `fn(w) => (0 - count[w], w)` |
| `reverse(xs)`, `contains(xs, v)`, `index_of(xs, v) -> Int` | |
| `map(xs, f)`, `filter(xs, f)`, `fold(xs, init, f)`, `all(xs, f)`, `any(xs, f)`, `sum(xs)` | |
| `min(a, b)`, `max(a, b)`, `abs(a)`, `quot`, `rem`, `fdiv`, `fmod`, `pow(a, n)` | Int |
| `range(a, b) -> List[Int]` | |
| `unwrap_or(o, d)`, `is_some(o)` | Opt |
| `fail(msg)` | stop with a run-time error |

I/O (only inside `io` functions): `read_all() -> Str` (all of stdin),
`read_lines() -> List[Str]` (stdin split on newlines, without a final empty
line), `print(x)` (writes `str(x)` and a newline), `write(s)` (no newline).

## Effects

A function marked `io` may call `io` functions and built-ins. A function
without `io` is pure: calling an `io` function from it is error `E301`.
Pure functions are deterministic, so the checker can call them freely.

## Contracts, examples and laws

```
fn quot_floor(a: Int, b: Int) -> Int
  requires b != 0
  ensures result * b <= a       // `result` is the return value
{ return fdiv(a, b) }

example parse_line("3 4") == {lo: 3, hi: 4}
law sort_keeps_length(xs: List[Int]) => len(sort(xs)) == len(xs)
law roundtrip(s: Str) requires all(chars(s), fn(c) => is_letter(c))
  => decode(encode(s)) == s
fn fast_sum(xs: List[Int]) -> Int refines slow_sum { ... }   // checked: fast_sum(x) == slow_sum(x)
```

- `requires` is checked when the function is called; `ensures` when it returns.
  Both are also checked at run time.
- `example e` must evaluate to `true`.
- `law name(params) [requires cond] => expr`: the checker generates hundreds of
  inputs for the parameters (small and edge values first: 0, -1, "", [], ...),
  keeps those satisfying `requires`, and reports the smallest input it finds
  that makes `expr` false.
- `refines g` on a function f is the law `f(args) == g(args)` for all args that
  satisfy f's `requires`. Use it to check a fast version against a simple one.
- Inside contracts and laws you may only call pure functions.

Extra string predicates for laws: `is_letter(c)`, `is_digit(c)`, `is_space(c)`.

## How to write Vow

Write the task's rules down as `example` lines (one per rule or edge case) and
the properties you expect as `law`s, next to the code they test. `vow check`
runs them all and prints the smallest failing input, so a bug in a rule you
wrote down is caught before any test runs.

## Diagnostics

Every error has a code, a location and a `fix:` line, e.g.

```
error[E204] at merge.vow:12:14: `/` is not defined on Int
  fix: use quot(a, b) to truncate toward zero or fdiv(a, b) to floor
error[E501] law merge_idempotent failed
  counterexample: xs = [{lo: 0, hi: 1}, {lo: 2, hi: 2}]
  merge(merge(xs)) = [{lo: 0, hi: 2}], merge(xs) = [{lo: 0, hi: 1}, {lo: 2, hi: 2}]
```

`vow check file.vow` (add `--json` for machine output), `vow build file.vow -o out.js`,
`vow run file.vow` (reads stdin).
