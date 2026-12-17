"""Eval tasks: language-agnostic stdin -> stdout programs.

Each task has a spec (what the agent sees), a reference solution in Python
(`ref(input_text) -> output_text`), a few visible examples and a seeded
generator of hidden cases that leans on the edge cases where bugs live.

Run `python3 eval/tasks.py` to write eval/cases/<task>/{visible,hidden}.json.
Hidden cases live outside the agents' workspaces and are graded after the run.
"""
from __future__ import annotations

import json
import random
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

HERE = Path(__file__).resolve().parent


@dataclass
class Task:
    name: str
    spec: str
    ref: Callable[[str], str]
    visible: list[str]
    gen: Callable[[random.Random], list[str]]
    tags: list[str] = field(default_factory=list)


# ---------------------------------------------------------------- intervals
def ref_intervals(inp: str) -> str:
    lines = inp.split("\n")
    n = int(lines[0])
    iv = sorted(tuple(map(int, lines[1 + i].split())) for i in range(n))
    out: list[list[int]] = []
    for a, b in iv:
        if out and a <= out[-1][1] + 1:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return "".join(f"{a} {b}\n" for a, b in out)


def gen_intervals(r: random.Random) -> list[str]:
    cases = ["0\n", "1\n5 5\n", "2\n1 2\n3 4\n", "2\n1 2\n4 5\n", "3\n1 10\n2 3\n4 5\n",
             "2\n-5 -1\n0 3\n", "2\n-5 -2\n0 3\n", "3\n5 6\n1 2\n3 4\n"]
    for _ in range(22):
        n = r.randint(1, 30)
        iv = []
        for _ in range(n):
            a = r.randint(-50, 50)
            iv.append((a, a + r.randint(0, 8)))
        cases.append(f"{n}\n" + "".join(f"{a} {b}\n" for a, b in iv))
    big = [(i * 3, i * 3 + 1) for i in range(2000)]
    cases.append(f"{len(big)}\n" + "".join(f"{a} {b}\n" for a, b in big))
    return cases


SPEC_INTERVALS = """\
Read a list of closed integer intervals and print them merged.

Input: the first line is n (0 <= n <= 100000). Each of the next n lines is two
integers `a b` with a <= b (values fit in 32-bit signed integers, may be negative).

Merge any two intervals that overlap OR are adjacent on the integers (e.g. [1,2]
and [3,4] merge into [1,4], because no integer lies between them; [1,2] and [4,5]
do not merge). Print the merged intervals sorted by start, one per line as `a b`.
If n is 0, print nothing.
"""

# ------------------------------------------------------------------- ledger
def ref_ledger(inp: str) -> str:
    bal: dict[str, int] = {}
    out = []
    for line in inp.split("\n"):
        if not line.strip():
            continue
        p = line.split()
        cmd = p[0]

        def amount(s: str) -> int | None:
            try:
                v = int(s)
            except ValueError:
                return None
            return v if v > 0 else None

        if cmd == "OPEN":
            if p[1] in bal:
                out.append("ERR exists")
            else:
                bal[p[1]] = 0
                out.append("OK")
        elif cmd == "BALANCE":
            out.append(str(bal[p[1]]) if p[1] in bal else "ERR unknown")
        elif cmd in ("DEPOSIT", "WITHDRAW"):
            name, amt = p[1], amount(p[2])
            if name not in bal:
                out.append("ERR unknown")
            elif amt is None:
                out.append("ERR amount")
            elif cmd == "WITHDRAW" and bal[name] < amt:
                out.append("ERR insufficient")
            else:
                bal[name] += amt if cmd == "DEPOSIT" else -amt
                out.append("OK")
        elif cmd == "TRANSFER":
            a, b, amt = p[1], p[2], amount(p[3])
            if a not in bal or b not in bal:
                out.append("ERR unknown")
            elif a == b:
                out.append("ERR self")
            elif amt is None:
                out.append("ERR amount")
            elif bal[a] < amt:
                out.append("ERR insufficient")
            else:
                bal[a] -= amt
                bal[b] += amt
                out.append("OK")
    out.append(f"TOTAL {sum(bal.values())}")
    return "".join(x + "\n" for x in out)


def gen_ledger(r: random.Random) -> list[str]:
    cases = ["", "BALANCE x\n", "OPEN a\nOPEN a\nBALANCE a\n",
             "OPEN a\nDEPOSIT a 0\nDEPOSIT a -5\nWITHDRAW a 1\n",
             "OPEN a\nOPEN b\nDEPOSIT a 10\nTRANSFER a a 5\nTRANSFER a c 5\nTRANSFER a b 10\nBALANCE a\nBALANCE b\n",
             "OPEN a\nDEPOSIT a 10\nWITHDRAW a 10\nWITHDRAW a 1\n",
             "OPEN a\nOPEN b\nTRANSFER a b 0\nTRANSFER c a 5\n"]
    names = ["alice", "bob", "carol", "dave", "erin"]
    for _ in range(23):
        cmds = []
        for _ in range(r.randint(5, 60)):
            k = r.random()
            n1, n2 = r.choice(names), r.choice(names)
            amt = r.choice([r.randint(1, 500), r.randint(1, 500), 0, -r.randint(1, 9)])
            if k < 0.2:
                cmds.append(f"OPEN {n1}")
            elif k < 0.45:
                cmds.append(f"DEPOSIT {n1} {amt}")
            elif k < 0.6:
                cmds.append(f"WITHDRAW {n1} {amt}")
            elif k < 0.85:
                cmds.append(f"TRANSFER {n1} {n2} {amt}")
            else:
                cmds.append(f"BALANCE {n1}")
        cases.append("".join(c + "\n" for c in cmds))
    return cases


SPEC_LEDGER = """\
Simulate a bank ledger. Read commands from stdin, one per line (ignore blank
lines), and print one result line per command, then a final total line.

Commands (names are non-empty tokens without spaces; AMT is an integer token):
  OPEN name             create account with balance 0
  DEPOSIT name AMT
  WITHDRAW name AMT
  TRANSFER from to AMT
  BALANCE name          print the balance as an integer

For each command print exactly one line, checking errors in this order:
- `ERR exists`        OPEN of an account that already exists
- `ERR unknown`       any named account does not exist (for TRANSFER, either one)
- `ERR self`          TRANSFER where from == to
- `ERR amount`        AMT is not a positive integer (zero or negative)
- `ERR insufficient`  WITHDRAW/TRANSFER of more than the source balance
- otherwise apply the change and print `OK` (BALANCE prints the number instead).
A failed command changes nothing. Balances never go negative.
After all commands print `TOTAL t` where t is the sum of all balances.
"""

# ---------------------------------------------------------------------- lru
def ref_lru(inp: str) -> str:
    from collections import OrderedDict

    lines = [l for l in inp.split("\n") if l.strip()]
    cap = int(lines[0])
    c: OrderedDict[str, str] = OrderedDict()
    out = []
    for line in lines[1:]:
        p = line.split()
        if p[0] == "GET":
            if p[1] in c:
                c.move_to_end(p[1])
                out.append(c[p[1]])
            else:
                out.append("-1")
        else:
            if cap == 0:
                continue
            if p[1] in c:
                c.move_to_end(p[1])
            c[p[1]] = p[2]
            if len(c) > cap:
                c.popitem(last=False)
    return "".join(x + "\n" for x in out)


def gen_lru(r: random.Random) -> list[str]:
    cases = ["0\nPUT a 1\nGET a\n", "1\nPUT a 1\nPUT b 2\nGET a\nGET b\n",
             "2\nPUT a 1\nPUT b 2\nGET a\nPUT c 3\nGET b\nGET a\nGET c\n",
             "2\nPUT a 1\nPUT a 2\nPUT b 3\nPUT c 4\nGET a\nGET b\n",
             "2\nPUT a 1\nPUT b 2\nPUT a 9\nPUT c 3\nGET a\nGET b\n", "3\n"]
    for _ in range(24):
        cap = r.randint(0, 5)
        ops = []
        keys = [chr(97 + i) for i in range(r.randint(1, 8))]
        for _ in range(r.randint(1, 80)):
            if r.random() < 0.5:
                ops.append(f"GET {r.choice(keys)}")
            else:
                ops.append(f"PUT {r.choice(keys)} {r.randint(0, 99)}")
        cases.append(f"{cap}\n" + "".join(o + "\n" for o in ops))
    return cases


SPEC_LRU = """\
Simulate a least-recently-used (LRU) cache.

Input: first line is the capacity C (0 <= C <= 100000). Each following line is
`GET k` or `PUT k v` (k and v are tokens without spaces).

- `GET k`: print the value stored for k, or `-1` if k is not cached. A hit makes k
  the most recently used.
- `PUT k v`: store v for k (overwriting any old value) and make k the most recently
  used. If the cache now holds more than C keys, evict the least recently used key.
  PUT prints nothing. With C = 0 nothing is ever stored.
"""

# ----------------------------------------------------------------- toposort
def ref_toposort(inp: str) -> str:
    import heapq

    nodes: set[str] = set()
    deps: dict[str, set[str]] = {}
    for line in inp.split("\n"):
        if not line.strip():
            continue
        name, _, rest = line.partition(":")
        name = name.strip()
        nodes.add(name)
        for d in rest.split():
            nodes.add(d)
            deps.setdefault(name, set()).add(d)
    indeg = {n: 0 for n in nodes}
    rev: dict[str, list[str]] = {n: [] for n in nodes}
    for n, ds in deps.items():
        for d in ds:
            indeg[n] += 1
            rev[d].append(n)
    h = [n for n in nodes if indeg[n] == 0]
    heapq.heapify(h)
    order = []
    while h:
        n = heapq.heappop(h)
        order.append(n)
        for m in rev[n]:
            indeg[m] -= 1
            if indeg[m] == 0:
                heapq.heappush(h, m)
    if len(order) != len(nodes):
        return "CYCLE\n"
    return "".join(n + "\n" for n in order)


def gen_toposort(r: random.Random) -> list[str]:
    cases = ["", "a:\n", "a: a\n", "b: a\nc: a\n", "a: b\nb: a\n", "z:\ny:\nx:\n",
             "build: compile test\ntest: compile\ncompile: fetch\n", "a: b\na: c\n",
             "a: b b\n"]
    for _ in range(21):
        k = r.randint(2, 14)
        names = r.sample([f"t{i}" for i in range(30)], k)
        lines = []
        for i, n in enumerate(names):
            ds = [names[j] for j in range(i) if r.random() < 0.25]
            lines.append(f"{n}: " + " ".join(ds))
        if r.random() < 0.3:
            a, b = r.sample(names, 2)
            lines.append(f"{a}: {b}")
            lines.append(f"{b}: {a}")
        r.shuffle(lines)
        cases.append("".join(l + "\n" for l in lines))
    return cases


SPEC_TOPOSORT = """\
Order tasks so every task comes after the tasks it depends on.

Input: lines of the form `name: dep1 dep2 ...` (the dependency list may be empty;
ignore blank lines; a name may appear on several lines, and its dependencies are
the union). Names are tokens of letters, digits and underscores. A name that only
appears as a dependency is still a task.

Print every task once, one per line, in dependency order. When several tasks are
ready, print the lexicographically smallest one first (compare names by byte
value). If the dependencies contain a cycle (including a task depending on
itself), print only `CYCLE`. Empty input prints nothing.
"""

# --------------------------------------------------------------------- calc
class _ParseErr(Exception):
    pass


class _Div0(Exception):
    pass


def _calc(s: str, syntax_only: bool = False) -> int:
    toks = re.findall(r"\d+|[-+*/%()]|\S", s)
    pos = 0

    def peek():
        return toks[pos] if pos < len(toks) else None

    def eat():
        nonlocal pos
        t = peek()
        pos += 1
        return t

    def expr():
        v = term()
        while peek() in ("+", "-"):
            op = eat()
            rhs = term()
            v = v + rhs if op == "+" else v - rhs
        return v

    def term():
        v = unary()
        while peek() in ("*", "/", "%"):
            op = eat()
            rhs = unary()
            if op == "*":
                v = v * rhs
            else:
                if rhs == 0:
                    if syntax_only:
                        v = 0
                        continue
                    raise _Div0()
                q = abs(v) // abs(rhs)
                if (v < 0) != (rhs < 0):
                    q = -q
                v = q if op == "/" else v - q * rhs
        return v

    def unary():
        if peek() == "-":
            eat()
            return -unary()
        return atom()

    def atom():
        t = eat()
        if t is None:
            raise _ParseErr()
        if t.isdigit():
            return int(t)
        if t == "(":
            v = expr()
            if eat() != ")":
                raise _ParseErr()
            return v
        raise _ParseErr()

    v = expr()
    if pos != len(toks):
        raise _ParseErr()
    return v


def ref_calc(inp: str) -> str:
    out = []
    for line in inp.split("\n"):
        if not line.strip():
            continue
        try:
            _calc(line, syntax_only=True)
            out.append(str(_calc(line)))
        except _Div0:
            out.append("ERR div0")
        except _ParseErr:
            out.append("ERR parse")
    return "".join(x + "\n" for x in out)


def gen_calc(r: random.Random) -> list[str]:
    fixed = ["1+2*3", "(1+2)*3", "7/2", "-7/2", "7/-2", "-7%3", "7%-3", "1/0", "5%0",
             "2*(3", "2+", ")", "--5", "-(2+3)*4", "10-2-3", "100/10/5", "2 * - 3",
             "1 2", "3+a", "1/0+", "(1/0", "8/(4-4)", "0/5", "-0", "(((1)))", "1-(-1)", "2147483647+1"]
    cases = ["".join(f + "\n" for f in fixed[i:i + 5]) for i in range(0, len(fixed), 5)]

    def rnd(d: int) -> str:
        if d == 0 or r.random() < 0.3:
            return str(r.randint(0, 20))
        k = r.random()
        if k < 0.15:
            return "-" + rnd(d - 1)
        if k < 0.3:
            return "(" + rnd(d - 1) + ")"
        return rnd(d - 1) + r.choice(["+", "-", "*", "/", "%", " + ", " * "]) + rnd(d - 1)

    for _ in range(25):
        cases.append("".join(rnd(4) + "\n" for _ in range(r.randint(1, 8))))
    return cases


SPEC_CALC = """\
Evaluate integer arithmetic expressions, one per line (ignore blank lines).

Grammar (spaces may appear between tokens):
  expr   := term (('+' | '-') term)*
  term   := unary (('*' | '/' | '%') unary)*
  unary  := '-' unary | atom
  atom   := non-negative decimal integer | '(' expr ')'
Operators of equal precedence are left-associative.

`/` is integer division that truncates toward zero (so -7/2 = -3 and 7/-2 = -3).
`%` is the remainder with the sign of the left operand (so -7%3 = -1, 7%-3 = 1),
so that (a/b)*b + a%b == a. Results are exact integers of any size (no overflow).

Print the value of each line. If the line does not match the grammar, print
`ERR parse`. Otherwise, if evaluating it divides or takes a remainder by zero,
print `ERR div0`. Check the whole line's syntax before evaluating anything: `1/0+`
prints `ERR parse`, not `ERR div0`.
"""

# ---------------------------------------------------------------------- rle
def ref_rle(inp: str) -> str:
    out = []
    for line in inp.split("\n"):
        if not line:
            continue
        cmd, s = line[0], line[2:]
        if cmd == "E":
            res = []
            i = 0
            while i < len(s):
                j = i
                while j < len(s) and s[j] == s[i]:
                    j += 1
                res.append(f"{j - i}{s[i]}")
                i = j
            out.append("".join(res))
        else:
            if not re.fullmatch(r"(?:[1-9]\d*[A-Za-z])*", s):
                out.append("ERR")
            else:
                out.append("".join(c * int(n) for n, c in re.findall(r"(\d+)([A-Za-z])", s)))
    return "".join(x + "\n" for x in out)


def gen_rle(r: random.Random) -> list[str]:
    cases = ["E aaab\nD 3a1b\n", "E \nD \n", "E a\nD 1a\n", "D 12x\nD 10a2b\n",
             "D a\nD 3\nD 0a\nD 03a\nD 3a3\n", "E aAaA\nE zzzzzzzzzzzz\n", "D 2a2a\n"]
    for _ in range(23):
        lines = []
        for _ in range(r.randint(1, 6)):
            s = "".join(r.choice("aab" if r.random() < 0.5 else "xyZ") * r.randint(1, 13)
                        for _ in range(r.randint(0, 6)))
            if r.random() < 0.5:
                lines.append("E " + s)
            else:
                enc = ref_rle("E " + s + "\n").rstrip("\n")
                if r.random() < 0.2 and enc:
                    enc = enc[:-1]
                lines.append("D " + enc)
        cases.append("".join(l + "\n" for l in lines))
    return cases


SPEC_RLE = """\
Run-length encode and decode strings of ASCII letters.

Each input line is `E <s>` or `D <s>`: a command letter, one space, then the rest
of the line (which may be empty). Skip completely empty lines.

- `E s`: s contains only letters A-Z/a-z (case-sensitive). Print the encoding:
  each maximal run of one character becomes `<count><char>`, e.g. `aaab` -> `3a1b`,
  `zzzzzzzzzzzz` -> `12z`. The empty string encodes to an empty line.
- `D s`: decode an encoding back to the string. A valid encoding is a sequence of
  zero or more `<count><letter>` pairs where count is a decimal integer >= 1 with no
  leading zeros (it may have several digits). Adjacent pairs may repeat a letter
  (`2a2a` decodes to `aaaa`). If s is not valid, print `ERR`.
"""

# ------------------------------------------------------------------- bigsum
def ref_bigsum(inp: str) -> str:
    xs = [int(l) for l in inp.split("\n") if l.strip()]
    s = 0
    best = 0
    for x in xs:
        s += x
        best = max(best, s)
    return f"{s}\n{best}\n"


def gen_bigsum(r: random.Random) -> list[str]:
    E18 = 10**18
    cases = ["", "5\n", "-5\n", "999999999999999999\n999999999999999999\n",
             "-999999999999999999\n-999999999999999999\n-999999999999999999\n",
             "9007199254740993\n", "9007199254740992\n1\n"]
    for _ in range(23):
        n = r.randint(1, 1500)
        scale = r.choice([100, E18, E18, 2**53])
        xs = [r.randint(-scale, scale) if r.random() < 0.4 else r.randint(0, scale) for _ in range(n)]
        cases.append("".join(f"{x}\n" for x in xs))
    return cases


SPEC_BIGSUM = """\
Read integers, one per line (ignore blank lines). Each integer x satisfies
|x| <= 10^18; there are at most 100000 of them.

Print two lines:
1. the exact sum of all the integers;
2. the maximum prefix sum, where the empty prefix counts (so this is never less
   than 0): max over k >= 0 of x1 + ... + xk.
Empty input prints `0` and `0`. The sums must be exact (they can exceed 64 bits).
"""

# ----------------------------------------------------------------- wordfreq
def ref_wordfreq(inp: str) -> str:
    first, _, text = inp.partition("\n")
    k = int(first)
    words = re.findall(r"[a-z0-9]+", text.lower())
    cnt: dict[str, int] = {}
    for w in words:
        cnt[w] = cnt.get(w, 0) + 1
    top = sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))[:k]
    return "".join(f"{w} {c}\n" for w, c in top)


def gen_wordfreq(r: random.Random) -> list[str]:
    cases = ["3\n", "0\nhello hello\n", "5\nThe the THE cat\n", "2\nb a b a c\n",
             "10\nit's don't it's\n", "2\nx1 x1 x2, x2. x10\n", "1\n  \n\n  \n",
             "3\nCafé café naïve\n"]
    vocab = ["alpha", "Beta", "gamma", "delta", "pi", "rho", "x9", "a", "b", "Ab"]
    for _ in range(22):
        k = r.randint(0, 8)
        words = [r.choice(vocab) for _ in range(r.randint(0, 120))]
        seps = [" ", "  ", ", ", ". ", "\n", "-", "!", "\t", "'"]
        text = "".join(w + r.choice(seps) for w in words)
        cases.append(f"{k}\n{text}\n")
    return cases


SPEC_WORDFREQ = """\
Print the k most frequent words in a text.

Input: the first line is k (0 <= k <= 1000). The rest of stdin (possibly empty,
possibly many lines) is the text.

A word is a maximal run of characters in [a-z0-9] after converting ASCII letters
A-Z to lowercase; every other character (including apostrophes, non-ASCII letters
and punctuation) separates words. Print up to k lines `word count`, by count
descending, ties broken by the word in ascending byte order. If there are fewer
than k distinct words, print them all.
"""

# ----------------------------------------------------------------- jsonfmt
class _JErr(Exception):
    pass


def _jparse(s: str):
    i = 0
    n = len(s)

    def ws():
        nonlocal i
        while i < n and s[i] in " \t\n\r":
            i += 1

    def val(depth):
        nonlocal i
        if depth > 500:
            raise _JErr()
        ws()
        if i >= n:
            raise _JErr()
        c = s[i]
        if c == "{":
            i += 1
            obj = {}
            ws()
            if i < n and s[i] == "}":
                i += 1
                return ("obj", obj)
            while True:
                ws()
                if i >= n or s[i] != '"':
                    raise _JErr()
                k = string()
                ws()
                if i >= n or s[i] != ":":
                    raise _JErr()
                i += 1
                obj[k] = val(depth + 1)
                ws()
                if i < n and s[i] == ",":
                    i += 1
                    continue
                if i < n and s[i] == "}":
                    i += 1
                    return ("obj", obj)
                raise _JErr()
        if c == "[":
            i += 1
            arr = []
            ws()
            if i < n and s[i] == "]":
                i += 1
                return ("arr", arr)
            while True:
                arr.append(val(depth + 1))
                ws()
                if i < n and s[i] == ",":
                    i += 1
                    continue
                if i < n and s[i] == "]":
                    i += 1
                    return ("arr", arr)
                raise _JErr()
        if c == '"':
            return ("str", string())
        for lit in ("true", "false", "null"):
            if s.startswith(lit, i):
                i += len(lit)
                return ("lit", lit)
        m = re.compile(r"-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?").match(s, i)
        if m and m.end() > i:
            i = m.end()
            return ("num", m.group(0))
        raise _JErr()

    def string():
        nonlocal i
        i += 1
        out = []
        while True:
            if i >= n:
                raise _JErr()
            c = s[i]
            if c == '"':
                i += 1
                return "".join(out)
            if ord(c) < 0x20:
                raise _JErr()
            if c == "\\":
                i += 1
                if i >= n:
                    raise _JErr()
                e = s[i]
                if e in '"\\/':
                    out.append(e)
                elif e in "bfnrt":
                    out.append({"b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t"}[e])
                elif e == "u":
                    h = s[i + 1:i + 5]
                    if not re.fullmatch(r"[0-9a-fA-F]{4}", h):
                        raise _JErr()
                    cp = int(h, 16)
                    i += 4
                    if 0xD800 <= cp < 0xDC00 and s[i + 1:i + 3] == "\\u" and re.fullmatch(r"[0-9a-fA-F]{4}", s[i + 3:i + 7]) \
                            and 0xDC00 <= int(s[i + 3:i + 7], 16) < 0xE000:
                        lo = int(s[i + 3:i + 7], 16)
                        cp = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00)
                        i += 6
                    out.append(chr(cp))
                else:
                    raise _JErr()
                i += 1
            else:
                out.append(c)
                i += 1

    v = val(0)
    ws()
    if i != n:
        raise _JErr()
    return v


def _jstr(s: str) -> str:
    out = ['"']
    for c in s:
        if c == '"':
            out.append('\\"')
        elif c == "\\":
            out.append("\\\\")
        elif c == "\n":
            out.append("\\n")
        elif c == "\t":
            out.append("\\t")
        elif c == "\r":
            out.append("\\r")
        elif ord(c) < 0x20 or 0xD800 <= ord(c) < 0xE000:
            out.append(f"\\u{ord(c):04x}")
        else:
            out.append(c)
    out.append('"')
    return "".join(out)


def _jfmt(v, ind: int) -> str:
    kind, x = v
    pad = "  " * (ind + 1)
    if kind == "obj":
        if not x:
            return "{}"
        items = [f"{pad}{_jstr(k)}: {_jfmt(x[k], ind + 1)}" for k in sorted(x, key=lambda k: k.encode("utf-16-be"))]
        return "{\n" + ",\n".join(items) + "\n" + "  " * ind + "}"
    if kind == "arr":
        if not x:
            return "[]"
        return "[\n" + ",\n".join(pad + _jfmt(e, ind + 1) for e in x) + "\n" + "  " * ind + "]"
    if kind == "str":
        return _jstr(x)
    return x


def ref_jsonfmt(inp: str) -> str:
    try:
        return _jfmt(_jparse(inp), 0) + "\n"
    except (_JErr, RecursionError):
        return "ERR\n"


def gen_jsonfmt(r: random.Random) -> list[str]:
    cases = ['{"b":1,"a":[true,false,null]}', "[]", "{}", "  42  ", "1.50", "1e5", "-0", "01", "1.", ".5",
             '{"a":1,}', "[1,2", '"\\u00e9\\ud83d\\ude00"', '"tab\\there"', '"\\x"', '{"a":1,"a":2}',
             '{"z":{},"y":[[]]}', '"\\/"', "nul", '["a" "b"]', '{"\\u0001":"\\u001f"}', "", "  ",
             '{"B":1,"a":2,"_":3}', '[1e-7, 2.0E+3, -12.5]', '"\\ud800"', '{"é":1,"e":2,"z":3}', "[1]x"]
    cases = [c + "\n" for c in cases]

    def rnd(d):
        k = r.random()
        if d == 0 or k < 0.3:
            return r.choice(["1", "-3.25", "0", "true", "null", '"hi"', '"a\\nb"', '"Q\\"q"', "6.02e23", '"ü"'])
        if k < 0.65:
            return "[" + ", ".join(rnd(d - 1) for _ in range(r.randint(0, 4))) + "]"
        keys = r.sample(["id", "name", "Zed", "alpha", "beta", "x1", "_k"], r.randint(0, 4))
        return "{" + ",".join(f'"{key}":{rnd(d - 1)}' for key in keys) + "}"

    for _ in range(14):
        cases.append(rnd(4) + "\n")
    return cases


SPEC_JSONFMT = """\
Read one JSON document (RFC 8259) from all of stdin and print it in canonical form.

Parsing rules: the whole input must be exactly one JSON value, optionally surrounded
by whitespace (space, tab, CR, LF). Anything else (trailing commas, leading zeros
like `01`, `1.` or `.5`, unknown escapes, raw control characters inside strings,
trailing garbage, empty input) is invalid: print `ERR`.
If an object repeats a key, the last value wins.

Output rules:
- Objects: `{`, newline, one member per line as `"key": value`, members separated by
  `,` at the end of the line, then `}` on its own line. Keys are sorted by comparing
  their UTF-16 code units (like JavaScript's default sort). Indent nested levels by
  two spaces per level. An empty object prints `{}`.
- Arrays: same layout with one element per line, in input order. Empty prints `[]`.
- Numbers: print the number's text exactly as it appeared in the input (so `1.50`,
  `1e5` and `-0` print unchanged).
- `true`, `false`, `null` print as is.
- Strings: decode escapes (including \\uXXXX and surrogate pairs), then re-encode:
  `"` -> `\\"`, `\\` -> `\\\\`, newline -> `\\n`, tab -> `\\t`, CR -> `\\r`; any other
  character below U+0020, and any unpaired surrogate, becomes `\\u` plus 4 lowercase
  hex digits. Every other character (including `/` and non-ASCII) is printed as
  itself in UTF-8.
End the output with a newline.
"""

# -------------------------------------------------------------------- dates
_MD = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


def _leap(y):
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)


def _parse_date(s):
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", s)
    if not m:
        return None
    y, mo, d = map(int, m.groups())
    if not (1 <= y <= 9999 and 1 <= mo <= 12):
        return None
    dim = 29 if mo == 2 and _leap(y) else _MD[mo - 1]
    if not 1 <= d <= dim:
        return None
    import datetime
    return datetime.date(y, mo, d)


def ref_dates(inp: str) -> str:
    import datetime
    out = []
    for line in inp.split("\n"):
        if not line.strip():
            continue
        p = line.split()
        try:
            if len(p) == 2 and p[0] == "weekday":
                d = _parse_date(p[1])
                out.append(d.strftime("%A") if d else "ERR")
            elif len(p) == 3 and p[1] == "+" and re.fullmatch(r"-?\d+", p[2]):
                d = _parse_date(p[0])
                if not d:
                    out.append("ERR")
                    continue
                o = d.toordinal() + int(p[2])
                if not 1 <= o <= datetime.date(9999, 12, 31).toordinal():
                    out.append("ERR")
                else:
                    out.append(datetime.date.fromordinal(o).isoformat())
            elif len(p) == 3 and p[1] == "-":
                a, b = _parse_date(p[0]), _parse_date(p[2])
                out.append(str((a - b).days) if a and b else "ERR")
            else:
                out.append("ERR")
        except Exception:
            out.append("ERR")
    return "".join(x + "\n" for x in out)


def gen_dates(r: random.Random) -> list[str]:
    fixed = ["2024-02-28 + 1", "2023-02-28 + 1", "1900-02-28 + 1", "2000-02-28 + 1", "2024-03-01 - 2024-02-01",
             "2023-03-01 - 2023-02-01", "weekday 2000-01-01", "weekday 1970-01-01", "weekday 0001-01-01",
             "2023-02-29 + 0", "2023-13-01 + 1", "2023-00-10 + 1", "2023-04-31 - 2023-04-01", "9999-12-31 + 1",
             "0001-01-01 + -1", "0001-01-01 - 9999-12-31", "2024-1-05 + 1", "weekday 2024-02-29", "2020-05-05 + -365",
             "2020-05-05 + 1000000", "hello", "2020-05-05 * 3", "1582-10-04 + 1", "2020-05-05 + 1.5"]
    cases = ["".join(f + "\n" for f in fixed[i:i + 4]) for i in range(0, len(fixed), 4)]
    for _ in range(24):
        lines = []
        for _ in range(r.randint(1, 6)):
            y, m, d = r.randint(1, 9999), r.randint(1, 12), r.randint(1, 31)
            ds = f"{y:04d}-{m:02d}-{d:02d}"
            k = r.random()
            if k < 0.35:
                lines.append(f"{ds} + {r.randint(-800000, 800000)}")
            elif k < 0.7:
                lines.append(f"{ds} - {r.randint(1, 9999):04d}-{r.randint(1, 12):02d}-{r.randint(1, 28):02d}")
            else:
                lines.append(f"weekday {ds}")
        cases.append("".join(l + "\n" for l in lines))
    return cases


SPEC_DATES = """\
Calendar arithmetic on the proleptic Gregorian calendar (the Gregorian leap-year
rules applied to all years, with no 1582 gap), for dates 0001-01-01 to 9999-12-31.

Each non-blank input line is one query; print one line per query:
- `D + N`   D is a date, N an integer (may be negative). Print the date N days
            after D as YYYY-MM-DD.
- `D1 - D2` print the number of days from D2 to D1 (D1 minus D2; may be negative).
- `weekday D` print the English weekday name of D (`Monday` ... `Sunday`).
Dates are written exactly as YYYY-MM-DD (4-digit year, 2-digit month and day) and
must exist (e.g. 2023-02-29 does not). Tokens are separated by single spaces.
Print `ERR` for any malformed line, invalid date, or result outside the range.
"""

# ------------------------------------------------------------------ stackvm
def ref_stackvm(inp: str) -> str:
    prog = []
    labels = {}
    for raw in inp.split("\n"):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if line.endswith(":") and re.fullmatch(r"[A-Za-z_]\w*:", line):
            if line[:-1] in labels:
                return "ERR duplicate label\n"
            labels[line[:-1]] = len(prog)
            continue
        prog.append(line.split())
    for ins in prog:
        op = ins[0]
        if op in ("push",):
            if len(ins) != 2 or not re.fullmatch(r"-?\d+", ins[1]):
                return "ERR bad instruction\n"
        elif op in ("jmp", "jz", "call"):
            if len(ins) != 2:
                return "ERR bad instruction\n"
            if ins[1] not in labels:
                return "ERR unknown label\n"
        elif op in ("add", "sub", "mul", "div", "mod", "dup", "swap", "drop", "over", "print", "ret", "halt", "lt", "eq"):
            if len(ins) != 1:
                return "ERR bad instruction\n"
        else:
            return "ERR bad instruction\n"
    st, calls, out = [], [], []
    pc, steps = 0, 0
    need = {"add": 2, "sub": 2, "mul": 2, "div": 2, "mod": 2, "lt": 2, "eq": 2, "swap": 2, "over": 2,
            "dup": 1, "drop": 1, "print": 1, "jz": 1}
    while pc < len(prog):
        steps += 1
        if steps > 100000:
            return "".join(out) + "ERR step limit\n"
        ins = prog[pc]
        op = ins[0]
        pc += 1
        if len(st) < need.get(op, 0):
            return "".join(out) + "ERR stack underflow\n"
        if op == "push":
            st.append(int(ins[1]))
        elif op in ("add", "sub", "mul", "div", "mod", "lt", "eq"):
            b, a = st.pop(), st.pop()
            if op in ("div", "mod") and b == 0:
                return "".join(out) + "ERR division by zero\n"
            if op == "add":
                st.append(a + b)
            elif op == "sub":
                st.append(a - b)
            elif op == "mul":
                st.append(a * b)
            elif op == "lt":
                st.append(1 if a < b else 0)
            elif op == "eq":
                st.append(1 if a == b else 0)
            else:
                q = abs(a) // abs(b)
                if (a < 0) != (b < 0):
                    q = -q
                st.append(q if op == "div" else a - q * b)
        elif op == "dup":
            st.append(st[-1])
        elif op == "swap":
            st[-1], st[-2] = st[-2], st[-1]
        elif op == "over":
            st.append(st[-2])
        elif op == "drop":
            st.pop()
        elif op == "print":
            out.append(f"{st.pop()}\n")
        elif op == "jmp":
            pc = labels[ins[1]]
        elif op == "jz":
            if st.pop() == 0:
                pc = labels[ins[1]]
        elif op == "call":
            if len(calls) >= 1000:
                return "".join(out) + "ERR call depth\n"
            calls.append(pc)
            pc = labels[ins[1]]
        elif op == "ret":
            if not calls:
                return "".join(out) + "ERR return without call\n"
            pc = calls.pop()
        elif op == "halt":
            break
    return "".join(out)


def gen_stackvm(r: random.Random) -> list[str]:
    fact = "push 20\ncall fact\nprint\nhalt\nfact:\ndup\njz base\ndup\npush 1\nsub\ncall fact\nmul\nret\nbase:\ndrop\npush 1\nret\n"
    loop = "push 0\ntop:\ndup\nprint\npush 1\nadd\ndup\npush 5\nlt\njz end\njmp top\nend:\n"
    cases = [fact, loop, "push 1\nadd\n", "push 7\npush 0\ndiv\n", "push -7\npush 2\ndiv\nprint\npush -7\npush 2\nmod\nprint\n",
             "x:\njmp x\n", "jmp nowhere\n", "push 1\npush\n", "frob\n", "ret\n", "a:\na:\n", "r:\ncall r\n",
             "push 99999999999999999999\npush 3\nmul\nprint\n", "push 1 # one\n# comment only\n  push 2\nadd\nprint\n",
             "push 5\nprint\nprint\n", "push 1\npush 2\nswap\nprint\nprint\n", "push 1\npush 2\nover\nprint\nprint\nprint\n",
             "push 3\njz skip\npush 4\nprint\nskip:\npush 0\njz done\npush 5\nprint\ndone:\n", "", "halt\npush 1\nprint\n",
             "push 2\npush 3\neq\nprint\npush 3\npush 3\neq\nprint\n", "push 1\nprint 2\n", "push 1x\n"]
    ops = ["add", "sub", "mul", "div", "mod", "dup", "swap", "drop", "over", "print", "lt", "eq"]
    for _ in range(7):
        lines = [f"push {r.randint(-9, 9)}" for _ in range(3)]
        for _ in range(r.randint(3, 15)):
            lines.append(r.choice(ops) if r.random() < 0.6 else f"push {r.randint(-20, 20)}")
        cases.append("".join(l + "\n" for l in lines))
    return cases


SPEC_STACKVM = """\
Interpret a small stack-machine program read from stdin. Values are integers of
unbounded size.

Lexing: on each line, `#` starts a comment to end of line; strip surrounding
whitespace; skip empty lines. A line `name:` (name = letter or underscore, then
letters, digits, underscores) defines a label pointing at the next instruction.
Every other line is an instruction: an opcode and its operands separated by spaces.

Instructions (a = second from top, b = top; "pop" removes):
  push N   push integer N (decimal, optional leading `-`)
  add sub mul       pop b, a; push a+b / a-b / a*b
  div mod           pop b, a; quotient truncated toward zero / remainder with the
                    sign of a (so (a div b)*b + (a mod b) = a)
  lt eq             pop b, a; push 1 if a<b / a==b else 0
  dup               push a copy of the top      swap   exchange the top two
  over              push a copy of the second   drop   pop and discard
  print             pop and print the value on its own line
  jmp L             jump to label L
  jz L              pop; jump to L if the value is 0
  call L            push the return position on a separate call stack, jump to L
  ret               pop the call stack and jump there
  halt              stop
Execution starts at the first instruction and stops after the last one or at halt.

Errors. Before running, validate the whole program; on the first problem print
only that error (checked in this order for the whole program):
  `ERR duplicate label` (a label defined twice), then, scanning instructions in
  order, `ERR bad instruction` (unknown opcode, wrong operand count, or push operand
  not an integer) or `ERR unknown label` (jmp/jz/call to an undefined label).
At run time, print the output so far, then one error line, and stop:
  `ERR stack underflow` (an instruction needs more values than the stack holds),
  `ERR division by zero`, `ERR return without call`, `ERR call depth` (a call when
  the call stack already holds 1000 entries), `ERR step limit` (about to execute
  the 100001st instruction).
"""


# ================================================================ HELD-OUT
# Written 2026-12-16 after Vow v0 was frozen (tag vow-v0). Not used to design Vow.

# ---------------------------------------------------------------- inventory
def ref_inventory(inp: str) -> str:
    stock: dict[str, int] = {}
    orders: dict[str, tuple[str, int, str]] = {}  # order -> (sku, qty, state)
    out = []

    def qty_ok(s):
        return re.fullmatch(r"[1-9]\d*", s) is not None

    for line in inp.split("\n"):
        p = line.split()
        if not p:
            continue
        cmd = p[0]
        if cmd == "ADD" and len(p) == 3:
            if not qty_ok(p[2]):
                out.append("ERR qty")
                continue
            stock[p[1]] = stock.get(p[1], 0) + int(p[2])
            out.append("OK")
        elif cmd == "RESERVE" and len(p) == 4:
            o, sku, q = p[1], p[2], p[3]
            if o in orders:
                out.append("ERR order exists")
            elif not qty_ok(q):
                out.append("ERR qty")
            elif sku not in stock:
                out.append("ERR unknown sku")
            else:
                reserved = sum(qq for (s, qq, st) in orders.values() if s == sku and st == "reserved")
                if stock[sku] - reserved < int(q):
                    out.append("ERR insufficient")
                else:
                    orders[o] = (sku, int(q), "reserved")
                    out.append("OK")
        elif cmd in ("CANCEL", "SHIP") and len(p) == 2:
            o = p[1]
            if o not in orders:
                out.append("ERR unknown order")
            elif orders[o][2] != "reserved":
                out.append("ERR not reserved")
            else:
                sku, q, _ = orders[o]
                if cmd == "SHIP":
                    stock[sku] -= q
                    orders[o] = (sku, q, "shipped")
                else:
                    orders[o] = (sku, q, "cancelled")
                out.append("OK")
        elif cmd == "STOCK" and len(p) == 2:
            sku = p[1]
            if sku not in stock:
                out.append("ERR unknown sku")
            else:
                reserved = sum(qq for (s, qq, st) in orders.values() if s == sku and st == "reserved")
                out.append(f"{stock[sku] - reserved} {reserved}")
        else:
            out.append("ERR bad command")
    return "".join(x + "\n" for x in out)


def gen_inventory(r: random.Random) -> list[str]:
    cases = ["", "STOCK x\n", "ADD a 0\nADD a 05\nADD a 5\nSTOCK a\n",
             "ADD a 5\nRESERVE o1 a 5\nRESERVE o2 a 1\nSTOCK a\nSHIP o1\nSTOCK a\nSHIP o1\n",
             "ADD a 3\nRESERVE o1 a 2\nCANCEL o1\nRESERVE o1 a 1\nCANCEL o1\nSTOCK a\n",
             "RESERVE o1 b 1\nSHIP zz\nFOO\nADD a\nADD a 2 3\n", "ADD a 2\nRESERVE o a -1\nRESERVE o a x\nSTOCK a\n"]
    skus = ["a", "b", "widget"]
    for _ in range(23):
        cmds = []
        orders = [f"o{i}" for i in range(6)]
        for _ in range(r.randint(3, 40)):
            k = r.random()
            if k < 0.25:
                cmds.append(f"ADD {r.choice(skus)} {r.choice([r.randint(1, 20), 0])}")
            elif k < 0.55:
                cmds.append(f"RESERVE {r.choice(orders)} {r.choice(skus)} {r.randint(1, 12)}")
            elif k < 0.7:
                cmds.append(f"SHIP {r.choice(orders)}")
            elif k < 0.8:
                cmds.append(f"CANCEL {r.choice(orders)}")
            else:
                cmds.append(f"STOCK {r.choice(skus)}")
        cases.append("".join(c + "\n" for c in cmds))
    return cases


SPEC_INVENTORY = """\
Track warehouse stock with order reservations. Read commands from stdin, one
per line (skip blank lines; tokens are separated by spaces), and print exactly
one line per command.

  ADD sku Q            add Q units of sku to stock (creates the sku if new)
  RESERVE order sku Q  reserve Q units of sku for a new order
  SHIP order           ship a reserved order: its units leave stock
  CANCEL order         cancel a reserved order: its units become available again
  STOCK sku            print `A R`: A = available units (stock minus units held by
                       reserved orders), R = units held by reserved orders

Q must be a positive integer written without a leading zero or sign (`5`, not
`05`, `+5`, `0` or `-1`). An order id can be used only once: a cancelled or
shipped order keeps its id.

Results, checked in this order:
- wrong number of tokens or unknown command: `ERR bad command`
- ADD with a bad Q: `ERR qty`
- RESERVE: `ERR order exists` (id already used), then `ERR qty`, then
  `ERR unknown sku` (never added), then `ERR insufficient` (Q > available)
- SHIP/CANCEL: `ERR unknown order`, then `ERR not reserved` (already shipped or
  cancelled)
- STOCK of a sku never added: `ERR unknown sku`
- otherwise `OK` (STOCK prints `A R`).
"""

# -------------------------------------------------------------------- roman
_ROM = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
        (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]


def _to_roman(n: int) -> str:
    s = ""
    for v, sym in _ROM:
        while n >= v:
            s += sym
            n -= v
    return s


def ref_roman(inp: str) -> str:
    canon = {_to_roman(i): i for i in range(1, 4000)}
    out = []
    for line in inp.split("\n"):
        if not line.strip():
            continue
        p = line.split(" ")
        if len(p) == 2 and p[0] == "toroman":
            if re.fullmatch(r"[1-9]\d*", p[1]) and int(p[1]) <= 3999:
                out.append(_to_roman(int(p[1])))
            else:
                out.append("ERR")
        elif len(p) == 2 and p[0] == "fromroman":
            out.append(str(canon[p[1]]) if p[1] in canon else "ERR")
        elif len(p) == 3 and p[0] == "add":
            a, b = canon.get(p[1]), canon.get(p[2])
            if a is None or b is None or a + b > 3999:
                out.append("ERR")
            else:
                out.append(_to_roman(a + b))
        else:
            out.append("ERR")
    return "".join(x + "\n" for x in out)


def gen_roman(r: random.Random) -> list[str]:
    fixed = ["toroman 1", "toroman 4", "toroman 3999", "toroman 4000", "toroman 0", "toroman 012", "toroman -5",
             "fromroman XIV", "fromroman IIII", "fromroman IC", "fromroman MCMXCIV", "fromroman xiv", "fromroman ",
             "fromroman VX", "fromroman MMMM", "fromroman XLIX", "add MM MM", "add MMMCMXCIX I", "add IV IV",
             "add I", "frobnicate", "fromroman CDXLIV", "fromroman IXI", "fromroman LL", "toroman 1994"]
    cases = ["".join(f + "\n" for f in fixed[i:i + 5]) for i in range(0, len(fixed), 5)]
    for _ in range(25):
        lines = []
        for _ in range(r.randint(1, 6)):
            k = r.random()
            n = r.randint(1, 3999)
            if k < 0.35:
                lines.append(f"toroman {n}")
            elif k < 0.7:
                s = _to_roman(n)
                if r.random() < 0.3:
                    i = r.randrange(len(s))
                    s = s[:i] + r.choice("IVXLCDM") + s[i + 1:]
                lines.append(f"fromroman {s}")
            else:
                lines.append(f"add {_to_roman(r.randint(1, 2500))} {_to_roman(r.randint(1, 2500))}")
        cases.append("".join(l + "\n" for l in lines))
    return cases


SPEC_ROMAN = """\
Convert between integers and Roman numerals (1 to 3999). Each non-blank input
line is one query; tokens are separated by single spaces. Print one line each:

- `toroman N`: N is a decimal integer with no sign and no leading zero. Print its
  Roman numeral, using the standard subtractive forms (4 = IV, 9 = IX, 40 = XL,
  90 = XC, 400 = CD, 900 = CM; 1994 = MCMXCIV).
- `fromroman S`: print the value of S, which must be the canonical numeral for
  some value in 1..3999, exactly as `toroman` would print it (uppercase only;
  `IIII`, `IC`, `VX`, `MMMM` and `xiv` are invalid).
- `add S T`: both canonical numerals; print the sum as a numeral.
Print `ERR` for anything invalid, including a result outside 1..3999 and any
other command.
"""

# ------------------------------------------------------------------- csvsum
def _csv_rows(text: str):
    rows, row, field = [], [], []
    i, n = 0, len(text)
    inq = False
    at_start = True
    while i < n:
        c = text[i]
        if inq:
            if c == '"':
                if i + 1 < n and text[i + 1] == '"':
                    field.append('"')
                    i += 2
                    continue
                inq = False
                i += 1
                if i < n and text[i] not in ",\n":
                    return None
                continue
            field.append(c)
            i += 1
            continue
        if c == '"':
            if field:
                return None
            inq = True
            i += 1
            continue
        if c == ",":
            row.append("".join(field))
            field = []
        elif c == "\n":
            row.append("".join(field))
            rows.append(row)
            row, field = [], []
        else:
            field.append(c)
        i += 1
    if inq:
        return None
    if field or row:
        row.append("".join(field))
        rows.append(row)
    return rows


def ref_csvsum(inp: str) -> str:
    first, _, text = inp.partition("\n")
    parts = first.split(" ")
    if len(parts) != 2:
        return "ERR\n"
    gcol, vcol = parts
    rows = _csv_rows(text)
    if rows is None or not rows:
        return "ERR\n"
    header = rows[0]
    if gcol not in header or vcol not in header or len(set(header)) != len(header):
        return "ERR\n"
    gi, vi = header.index(gcol), header.index(vcol)
    tot: dict[str, int] = {}
    for row in rows[1:]:
        if row == [""]:
            continue
        if len(row) != len(header) or not re.fullmatch(r"-?\d+", row[vi]):
            return "ERR\n"
        tot[row[gi]] = tot.get(row[gi], 0) + int(row[vi])
    return "".join(f"{g}\t{v}\n" for g, v in sorted(tot.items(), key=lambda kv: kv[0].encode()))


def gen_csvsum(r: random.Random) -> list[str]:
    cases = ["city amount\ncity,amount\nParis,3\nRome,4\nParis,-1\n", "a b\na,b\n", "a b\n",
             'name n\nname,n\n"Smith, J",2\n"Smith, J",5\n', 'k v\nk,v\n"say ""hi""",1\n',
             'k v\nk,v\n"multi\nline",7\nx,1\n', "k v\nk,v,w\n1,2,3\n", "k zz\nk,v\na,1\n",
             'k v\nk,v\n"unterminated,1\n', 'k v\nk,v\na"b,1\n', "k v\nk,v\na,1.5\n", "k v\nk,v\na,\n",
             "k v\nk,v\na,1\n\nb,2\n", "k v\nk,v\na,1", 'k v\nk,v\n"a"x,1\n', "k v\nk,v\nb,1\na,2\nB,3\n_,4\n",
             "k v\nk,k\na,1\n", "v v\nv\n5\n6\n"]
    names = ["east", "west", "North", "a,b", 'q"t', "z z", ""]
    for _ in range(12):
        cols = ["region", "amt", "note"]
        r.shuffle(cols)
        lines = [",".join(cols)]
        for _ in range(r.randint(0, 12)):
            vals = {"region": r.choice(names), "amt": str(r.randint(-50, 99)), "note": r.choice(["", "x", "a,b", "l1\nl2"])}
            enc = []
            for c in cols:
                v = vals[c]
                enc.append('"' + v.replace('"', '""') + '"' if any(ch in v for ch in ',"\n') or r.random() < 0.15 else v)
            lines.append(",".join(enc))
        cases.append("region amt\n" + "\n".join(lines) + "\n")
    return cases


SPEC_CSVSUM = """\
Sum a numeric CSV column grouped by another column.

Input: the first line is `G V`: the names of the group column and the value
column, separated by one space. The rest of stdin is CSV text:
- Records end with a newline (`\\n`); the last record may lack it. A record that
  is a single empty field (an empty line) is skipped.
- Fields are separated by commas. A field may be quoted with `"`: inside quotes,
  commas and newlines are literal and `""` stands for one `"`. A quoted field
  must start at the beginning of the field and the closing quote must be
  followed by a comma, a newline or the end of input. A `"` inside an unquoted
  field, or a quote that is never closed, is invalid.
- The first record is the header. Header names must be distinct and must
  include G and V.
- Every other record must have as many fields as the header, and its V field must
  be an integer (optional `-`, then digits).

Print one line per distinct group value: the group value, a tab, and the sum of
V for that group. Order lines by group value in ascending byte order. Print
nothing if there are no data records. If anything is invalid, print only `ERR`.
"""


TASKS = [
    Task("intervals", SPEC_INTERVALS, ref_intervals,
         ["3\n1 3\n2 6\n8 10\n", "2\n1 2\n3 4\n"], gen_intervals, ["sorting", "edge-cases"]),
    Task("ledger", SPEC_LEDGER, ref_ledger,
         ["OPEN a\nOPEN b\nDEPOSIT a 100\nTRANSFER a b 30\nBALANCE b\nWITHDRAW b 50\n"],
         gen_ledger, ["state", "invariants"]),
    Task("lru", SPEC_LRU, ref_lru,
         ["2\nPUT a 1\nPUT b 2\nGET a\nPUT c 3\nGET b\nGET c\n"], gen_lru, ["state"]),
    Task("toposort", SPEC_TOPOSORT, ref_toposort,
         ["build: compile test\ntest: compile\ncompile:\n", "a: b\nb: a\n"], gen_toposort, ["graphs"]),
    Task("calc", SPEC_CALC, ref_calc,
         ["1+2*3\n(1+2)*3\n-7/2\n1/0\n2*(3\n"], gen_calc, ["parsing", "semantics-trap"]),
    Task("rle", SPEC_RLE, ref_rle,
         ["E aaab\nD 3a1b\nD 0a\n"], gen_rle, ["strings", "validation"]),
    Task("bigsum", SPEC_BIGSUM, ref_bigsum,
         ["3\n-10\n4\n"], gen_bigsum, ["numeric", "semantics-trap"]),
    Task("wordfreq", SPEC_WORDFREQ, ref_wordfreq,
         ["2\nthe cat and the hat\nThe end\n"], gen_wordfreq, ["strings", "sorting"]),
    Task("jsonfmt", SPEC_JSONFMT, ref_jsonfmt,
         ['{"b": [1, 2.50, {}], "a": "x\\u00e9\\n"}\n', "[1,]\n"], gen_jsonfmt, ["parsing", "hard", "ecosystem-trap"]),
    Task("dates", SPEC_DATES, ref_dates,
         ["2024-02-28 + 2\n2024-03-01 - 2023-03-01\nweekday 2024-01-01\n2023-02-29 + 1\n"], gen_dates,
         ["calendar", "hard", "ecosystem-trap"]),
    Task("stackvm", SPEC_STACKVM, ref_stackvm,
         ["push 2\npush 3\nadd\nprint\npush 1\njz skip\npush 9\nprint\nskip:\npush 7\npush 0\ndiv\n"], gen_stackvm,
         ["interpreter", "hard"]),
]

HELDOUT = [
    Task("inventory", SPEC_INVENTORY, ref_inventory,
         ["ADD a 5\nRESERVE o1 a 3\nSTOCK a\nRESERVE o2 a 3\nSHIP o1\nSTOCK a\n"], gen_inventory, ["state", "heldout"]),
    Task("roman", SPEC_ROMAN, ref_roman,
         ["toroman 1994\nfromroman XIV\nfromroman IIII\nadd X V\n"], gen_roman, ["validation", "heldout"]),
    Task("csvsum", SPEC_CSVSUM, ref_csvsum,
         ['city amount\ncity,amount\nParis,3\n"Rome, IT",4\nParis,-1\n'], gen_csvsum, ["parsing", "heldout"]),
]
TASKS = TASKS + HELDOUT

# ======================================================= held-out set 2
# Written 2026-12-16 after Vow v0.1 was evaluated and BEFORE any Vow v0.2
# change, so v0.2 is scored on tasks nobody tuned it against.

# ------------------------------------------------------------------- semver
_SV_ID = re.compile(r"[0-9A-Za-z-]+")


def _sv_parse(s: str):
    m = re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-([^+]*))?(?:\+(.*))?", s)
    if not m:
        return None
    pre = m.group(4)
    build = m.group(5)
    pids = []
    if pre is not None:
        for x in pre.split("."):
            if not _SV_ID.fullmatch(x):
                return None
            if x.isdigit() and len(x) > 1 and x[0] == "0":
                return None
            pids.append(x)
    if build is not None:
        for x in build.split("."):
            if not _SV_ID.fullmatch(x):
                return None
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)), pids)


def _sv_key(v):
    major, minor, patch, pids = v
    ids = [(0, int(x), "") if x.isdigit() else (1, 0, x) for x in pids]
    # a version without pre-release sorts after any pre-release of the same core
    return (major, minor, patch, 1 if not pids else 0, ids)


def ref_semver(inp: str) -> str:
    good, bad = [], 0
    for line in inp.split("\n"):
        if line == "":
            continue
        v = _sv_parse(line)
        if v is None:
            bad += 1
        else:
            good.append((_sv_key(v), line))
    good.sort(key=lambda t: t[0])  # stable: equal precedence keeps input order
    return "".join(l + "\n" for _, l in good) + f"invalid {bad}\n"


def gen_semver(r: random.Random) -> list[str]:
    fixed = ["1.0.0", "1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-alpha.beta", "1.0.0-beta", "1.0.0-beta.2",
             "1.0.0-beta.11", "1.0.0-rc.1", "1.0.0+build", "1.0.0+001", "01.0.0", "1.0", "1.0.0-", "1.0.0-01",
             "1.0.0-0A", "1.0.0+", "1.0.0-a..b", "1.0.0+x..y", "v1.0.0", " 1.0.0", "1.0.0-x_y", "2.0.0",
             "10.0.0", "9.0.0", "1.10.0", "1.9.0", "123456789012345678901234567890.0.0",
             "123456789012345678901234567889.0.0", "0.0.0", "1.0.0-alpha.-1", "1.0.0-alpha.1a",
             "1.0.0-1.2", "1.0.0-1.10", "1.0.0-a+b+c", "1.0.0-a-b", "1.0.0-000", "1.0.0-0"]
    cases = ["\n".join(r.sample(fixed, 8)) + "\n" for _ in range(6)]
    cases.append("\n".join(fixed) + "\n")
    cases.append("1.0.0+a\n1.0.0+b\n1.0.0\n1.0.0+a\n")
    cases.append("\n\n")
    cases.append("1.2.3")  # no trailing newline

    def ident(numeric_ok=True):
        k = r.random()
        if k < 0.4 and numeric_ok:
            return str(r.randint(0, 20))
        return "".join(r.choice("abcxyz-09") for _ in range(r.randint(1, 4)))

    for _ in range(20):
        lines = []
        for _ in range(r.randint(1, 10)):
            core = ".".join(str(r.choice([0, 1, 2, 10, r.randint(0, 99)])) for _ in range(3))
            v = core
            if r.random() < 0.5:
                v += "-" + ".".join(ident() for _ in range(r.randint(1, 3)))
            if r.random() < 0.25:
                v += "+" + ".".join(ident() for _ in range(r.randint(1, 2)))
            if r.random() < 0.15:
                i = r.randrange(len(v))
                v = v[:i] + r.choice([".", "", "0", "+", "-", "_"]) + v[i + 1:]
            lines.append(v)
        cases.append("\n".join(lines) + "\n")
    return cases


SPEC_SEMVER = """\
Sort Semantic Versions. Each input line is one candidate version; empty lines
are skipped. A line is valid if it is exactly (no other characters, no spaces):

    MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]

- MAJOR, MINOR and PATCH are decimal integers with no leading zero (`0` itself
  is fine). They can have up to 30 digits.
- PRERELEASE is one or more identifiers separated by `.`. Each identifier is a
  non-empty run of `[0-9A-Za-z-]`; an identifier made only of digits must not
  have a leading zero (`0` is fine, `01` is invalid).
- BUILD is one or more identifiers separated by `.`, each a non-empty run of
  `[0-9A-Za-z-]` (leading zeros allowed).

Precedence: compare MAJOR, MINOR, PATCH numerically. If they are equal, a version
with a PRERELEASE is lower than one without. Two PRERELEASEs compare identifier by
identifier from the left: numeric identifiers compare numerically, other
identifiers compare by ASCII order, a numeric identifier is lower than a
non-numeric one, and if all shared identifiers are equal the one with fewer
identifiers is lower. BUILD is ignored for precedence.

Print the valid lines, exactly as written, from lowest to highest precedence.
Lines with equal precedence keep their input order. Then print `invalid K`,
where K is the number of invalid lines.
"""

# --------------------------------------------------------------------- wrap


def ref_wrap(inp: str) -> str:
    lines = inp.split("\n")
    if not re.fullmatch(r"[1-9]\d*", lines[0]) or int(lines[0]) > 200:
        return "ERR\n"
    w = int(lines[0])
    paras, cur = [], []
    for line in lines[1:]:
        words = [x for x in line.split(" ") if x]
        if not words:
            if cur:
                paras.append(cur)
                cur = []
        else:
            cur.extend(words)
    if cur:
        paras.append(cur)
    out_paras = []
    for words in paras:
        out, line = [], ""
        for word in words:
            if line and len(line) + 1 + len(word) <= w:
                line += " " + word
                continue
            if line:
                out.append(line)
                line = ""
            while len(word) > w:
                out.append(word[:w])
                word = word[w:]
            line = word
        if line:
            out.append(line)
        out_paras.append("\n".join(out))
    return "".join(p + "\n" for p in "\n\n".join(out_paras).split("\n")) if out_paras else ""


def gen_wrap(r: random.Random) -> list[str]:
    cases = [
        "10\nthe quick brown fox jumps over the lazy dog\n",
        "5\nabcdefghijkl mn\n",
        "5\nabcde fghij\n",
        "4\nabcdefgh\n",
        "3\na b c d e f g\n",
        "1\nab c\n",
        "0\nhello\n",
        "201\nhello\n",
        "07\nhello\n",
        "x\nhello\n",
        "8\n\n\n  lead   and   trail  \n\n\n\nsecond para\nsame para\n\n",
        "6\n",
        "6\n\n\n",
        "200\n" + " ".join(["w"] * 150) + "\n",
        "12\nexactly12chr next\n",
    ]
    vocab = ["a", "an", "the", "word", "longer", "tiny", "extraordinarily", "x", "lorem", "ipsum", "dolor",
             "supercalifragilistic", "ok", "zz"]
    for _ in range(20):
        w = r.choice([1, 2, 3, 5, 7, 10, 13, 20, 40])
        parts = [str(w)]
        for _ in range(r.randint(1, 4)):
            for _ in range(r.randint(1, 3)):
                ws = [r.choice(vocab) for _ in range(r.randint(0, 8))]
                sep = lambda: " " * r.choice([1, 1, 1, 2, 3])
                parts.append(sep().join(ws) if r.random() < 0.8 else sep() + sep().join(ws) + sep())
            parts.extend([""] * r.choice([1, 1, 2]))
        cases.append("\n".join(parts) + ("\n" if r.random() < 0.8 else ""))
    return cases


SPEC_WRAP = """\
Word-wrap text to a width.

Input: the first line is the width W, a decimal integer from 1 to 200 with no
sign and no leading zero; otherwise print only `ERR`. The rest of the input is
text. A word is a maximal run of characters other than space and newline. A
paragraph is a run of lines that contain at least one word; paragraphs are
separated by one or more lines with no words (empty or only spaces).

Wrap each paragraph greedily: put each word on the current output line, after a
single space, if the line then stays at most W characters long; otherwise start a
new line with it. A word longer than W starts a new line (unless the current line
is empty) and is cut into pieces of exactly W characters, each on its own line;
the remainder (if any, shorter than W) begins the next line, and later words may
follow it on that line as usual.

Print the wrapped paragraphs with exactly one empty line between consecutive
paragraphs. Every printed line ends with a newline. If there are no words, print
nothing.
"""

# -------------------------------------------------------------------- paths
_MOD = 1_000_000_007


def ref_paths(inp: str) -> str:
    import heapq
    toks = inp.split()
    it = iter(toks)
    n, m = int(next(it)), int(next(it))
    adj = [[] for _ in range(n + 1)]
    for _ in range(m):
        u, v, w = int(next(it)), int(next(it)), int(next(it))
        adj[u].append((v, w))
    q = int(next(it))
    out = []
    for _ in range(q):
        s, t = int(next(it)), int(next(it))
        dist = [None] * (n + 1)
        cnt = [0] * (n + 1)
        dist[s], cnt[s] = 0, 1
        done = [False] * (n + 1)
        h = [(0, s)]
        while h:
            d, u = heapq.heappop(h)
            if done[u]:
                continue
            done[u] = True
            for v, w in adj[u]:
                nd = d + w
                if dist[v] is None or nd < dist[v]:
                    dist[v], cnt[v] = nd, cnt[u]
                    heapq.heappush(h, (nd, v))
                elif nd == dist[v]:
                    cnt[v] = (cnt[v] + cnt[u]) % _MOD
        out.append(f"{dist[t]} {cnt[t] % _MOD}" if dist[t] is not None else "-1 0")
    return "".join(x + "\n" for x in out)


def gen_paths(r: random.Random) -> list[str]:
    def fmt(n, edges, qs):
        return f"{n} {len(edges)}\n" + "".join(f"{u} {v} {w}\n" for u, v, w in edges) + \
            f"{len(qs)}\n" + "".join(f"{s} {t}\n" for s, t in qs)

    cases = [
        fmt(1, [], [(1, 1)]),
        fmt(2, [(1, 2, 5)], [(1, 2), (2, 1), (2, 2)]),
        fmt(3, [(1, 2, 1), (1, 2, 1), (2, 3, 1), (1, 3, 2)], [(1, 3)]),
        fmt(2, [(1, 1, 3), (1, 2, 1000000000), (1, 2, 1000000000)], [(1, 2)]),
    ]
    # ladder: 2^k shortest paths, exceeds the modulus
    k = 40
    edges = []
    for i in range(k):
        a, b = 2 * i + 1, 2 * i + 3
        edges += [(a, a + 1, 1), (a, b, 2), (a + 1, b, 1)]
    cases.append(fmt(2 * k + 1, edges, [(1, 2 * k + 1), (2 * k + 1, 1), (3, 2 * k + 1)]))
    # long heavy chain: distance exceeds 2^32
    n = 3000
    cases.append(fmt(n, [(i, i + 1, 1000000000) for i in range(1, n)], [(1, n), (n, 1), (1500, 1501)]))
    for _ in range(24):
        n = r.choice([3, 5, 8, 20, 60, 300])
        m = r.randint(0, n * 3)
        ws = r.choice([(1, 3), (1, 10), (1, 1000000000), (5, 5)])
        edges = [(r.randint(1, n), r.randint(1, n), r.randint(*ws)) for _ in range(m)]
        qs = [(r.randint(1, n), r.randint(1, n)) for _ in range(r.randint(1, 8))]
        cases.append(fmt(n, edges, qs))
    return cases


SPEC_PATHS = """\
Shortest paths with path counts in a weighted directed graph.

Input (whitespace-separated integers, always well-formed): `N M`, then M edges
`u v w` (a directed edge from u to v of weight w; 1 <= u, v <= N; 1 <= w <=
1000000000; there may be parallel edges and self-loops), then `Q`, then Q
queries `s t`. N is at most 3000, M at most 10000, Q at most 10.

For each query print one line: the length of the shortest path from s to t and
the number of distinct shortest paths from s to t modulo 1000000007, separated by
a space. Paths are sequences of edges, so parallel edges give different paths.
The path from s to itself with no edges has length 0 (count 1). If t is not
reachable from s, print `-1 0`.
"""

HELDOUT2 = [
    Task("semver", SPEC_SEMVER, ref_semver,
         ["1.0.0\n1.0.0-alpha\n1.0.0-alpha.1\n1.0.0-beta.11\n1.0.0-beta.2\n01.0.0\n2.0.0+build.5\n"],
         gen_semver, ["parsing", "heldout2"]),
    Task("wrap", SPEC_WRAP, ref_wrap,
         ["10\nthe quick brown fox jumps over the lazy dog\n\nsecond paragraph\n"], gen_wrap, ["text", "heldout2"]),
    Task("paths", SPEC_PATHS, ref_paths,
         ["4 5\n1 2 1\n1 3 1\n2 4 1\n3 4 1\n1 4 3\n2\n1 4\n4 1\n"], gen_paths, ["algorithm", "heldout2"]),
]
TASKS = TASKS + HELDOUT2


# ======================================================= set 3: portable tasks
# Written 2026-12-16 for the cross-language first-try run (firsttry/). Every task
# fits in 64-bit integers and needs nothing beyond what the standard libraries of
# Python, Go, TypeScript/JavaScript, Rust, C and C++ all have. Several test
# explicit error handling (overflow, malformed input), the axis where languages
# differ most in how they surface mistakes.

# -------------------------------------------------------------------- stats
SPEC_STATS = """\
Read integers, one per line, and print summary statistics.

A line is either empty (skip it) or exactly an optional `-` followed by one or
more decimal digits (leading zeros are allowed), with no spaces or other
characters, whose value v satisfies -1000000000 <= v <= 1000000000. The last
line may lack its newline. At most 100000 lines.

If any line is invalid (anything else, including a line of only spaces, `+5`,
`1.0`, or a value out of range however many digits it has), print only
`ERR <n>`, where n is the 1-based number of the first invalid line, counting
every line including empty ones.

Otherwise, if there are no integers, print `EMPTY`. Otherwise print four lines:
  sum <s>
  min <a> max <b>
  median <m>          the lower median: sort ascending, take the element at
                      0-based index (count - 1) / 2 (integer division)
  mean <p>/<q>        the exact mean as a reduced fraction, q >= 1; the sign
                      goes on p (e.g. `-3/2`, `5/1`, `0/1`)
"""


def ref_stats(inp: str) -> str:
    lines = inp.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    xs = []
    for i, ln in enumerate(lines, 1):
        if ln == "":
            continue
        if not re.fullmatch(r"-?[0-9]+", ln) or abs(int(ln)) > 10**9:
            return f"ERR {i}\n"
        xs.append(int(ln))
    if not xs:
        return "EMPTY\n"
    from math import gcd
    s = sum(xs)
    n = len(xs)
    g = gcd(abs(s), n)
    ys = sorted(xs)
    return f"sum {s}\nmin {ys[0]} max {ys[-1]}\nmedian {ys[(n - 1) // 2]}\nmean {s // g}/{n // g}\n"


def gen_stats(r: random.Random) -> list[str]:
    out = ["", "\n\n", "7\n", "-0\n", "0007\n-0003\n", "5\n-5\n", "1\n2\n", "1\n2\n3\n4\n",
           "1000000000\n1000000000\n1000000000\n", "-1000000000\n" * 3, "1000000001\n", "-1000000001\n",
           "99999999999999999999999\n", "5\n \n6\n", "5\n+5\n", "5\n1.0\n", "3\n\n\nx\n", "4\n-\n", "4\n- 4\n",
           "1\n2\n3", "10\n-3\n"]
    for n in [10, 1000, 100000]:
        out.append("".join(f"{r.choice([10**9, -10**9, r.randint(-10**9, 10**9)])}\n" for _ in range(n)))
    out.append("".join(f"{r.randint(-5, 5)}\n" for _ in range(999)) + "\n" * 3)
    out.append("".join(f"{r.randint(-100, 100)}\n" for _ in range(500)) + "12a\n")
    out.append("\n".join(str(r.randint(-10**9, 10**9)) for _ in range(77)))
    return out


# ----------------------------------------------------------------- brackets
SPEC_BRACKETS = """\
Check bracket balance, one line at a time.

Each input line is one string of printable ASCII characters (spaces included).
Skip completely empty lines. The brackets are the pairs `()`, `[]`, `{}` and
`<>`; every other character is ignored. For each line print one result:

- `OK <d>` if every bracket is matched by the correct partner in proper nesting
  order; d is the maximum nesting depth (0 if the line has no brackets).
- `ERR <c>` otherwise, where c is a 1-based column:
  - scanning left to right, at the first closing bracket that does not match
    the most recent unclosed opener (or arrives with nothing open), c is that
    closing bracket's column;
  - if the scan ends with openers still unclosed, c is the column of the most
    recently opened one that is still unclosed.
"""

_BR_PAIRS = {")": "(", "]": "[", "}": "{", ">": "<"}


def ref_brackets(inp: str) -> str:
    out = []
    for line in inp.split("\n"):
        if line == "":
            continue
        st: list[tuple[str, int]] = []
        depth = 0
        bad = None
        for i, ch in enumerate(line, 1):
            if ch in "([{<":
                st.append((ch, i))
                depth = max(depth, len(st))
            elif ch in _BR_PAIRS:
                if not st or st[-1][0] != _BR_PAIRS[ch]:
                    bad = i
                    break
                st.pop()
        if bad is None and st:
            bad = st[-1][1]
        out.append(f"ERR {bad}" if bad is not None else f"OK {depth}")
    return "".join(x + "\n" for x in out)


def gen_brackets(r: random.Random) -> list[str]:
    fixed = ["()\n", "([]{<>})\n", "(]\n", "((\n", "a(b)c\n", "no brackets here\n", ")\n", "(()\n", "())\n",
             "<<>>><\n", "{[()()]}[\n", "  ( x ]  \n", "\n\n(\n\n", "x\n\ny\n", "a<b and c>d\n", "(((((((((())))))))))\n"]
    out = ["".join(fixed[:8]), "".join(fixed[8:])]
    for k in range(25):
        lines = []
        for _ in range(r.randint(1, 30)):
            if r.random() < 0.5:  # balanced, maybe corrupted
                s = ""
                st = []
                for _ in range(r.randint(0, 40)):
                    if st and r.random() < 0.45:
                        s += {"(": ")", "[": "]", "{": "}", "<": ">"}[st.pop()]
                    elif r.random() < 0.7:
                        c = r.choice("([{<")
                        st.append(c)
                        s += c
                    else:
                        s += r.choice("ab xy=+-")
                while st:
                    s += {"(": ")", "[": "]", "{": "}", "<": ">"}[st.pop()]
                if r.random() < 0.5 and s:
                    i = r.randrange(len(s))
                    s = s[:i] + r.choice("()[]{}<>") + s[i + 1:]
                lines.append(s)
            else:
                lines.append("".join(r.choice("()[]{}<> a") for _ in range(r.randint(1, 30))))
        out.append("".join(x + "\n" for x in lines if x))
    out.append("(" * 5000 + ")" * 5000 + "\n" + "[" * 3000 + "\n")
    return out


# --------------------------------------------------------------------- grid
SPEC_GRID = """\
Find the shortest path through a grid maze.

Input: the first line is `R C`: two decimal integers, 1 <= R, C <= 300,
separated by one space (this line is always well-formed). Then come R lines, the
rows of the grid, each meant to be exactly C characters from `.` (open), `#`
(wall), `S` (start) and `E` (end). The last line may lack its newline; ignore
anything after the R-th row.

If any of the R rows is missing, has a length other than C, or contains a
character outside `.#SE`, or the grid does not have exactly one `S` and exactly
one `E`, print `ERR`.

Otherwise print the minimum number of moves from S to E, where a move goes one
cell up, down, left or right onto any non-wall cell (S and E are open), or `-1`
if E cannot be reached.
"""


def ref_grid(inp: str) -> str:
    lines = inp.split("\n")
    r_, c_ = map(int, lines[0].split())
    rows = lines[1:1 + r_]
    if len(rows) < r_ or any(len(x) != c_ or any(ch not in ".#SE" for ch in x) for x in rows):
        return "ERR\n"
    cells = "".join(rows)
    if cells.count("S") != 1 or cells.count("E") != 1:
        return "ERR\n"
    s = cells.index("S")
    from collections import deque
    dist = {s: 0}
    q = deque([s])
    while q:
        u = q.popleft()
        if cells[u] == "E":
            return f"{dist[u]}\n"
        y, x = divmod(u, c_)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < r_ and 0 <= nx < c_:
                v = ny * c_ + nx
                if cells[v] != "#" and v not in dist:
                    dist[v] = dist[u] + 1
                    q.append(v)
    return "-1\n"


def _grid(r: random.Random, h: int, w: int, wall: float) -> list[list[str]]:
    g = [["#" if r.random() < wall else "." for _ in range(w)] for _ in range(h)]
    cells = [(y, x) for y in range(h) for x in range(w)]
    (sy, sx), (ey, ex) = r.sample(cells, 2) if len(cells) > 1 else (cells[0], cells[0])
    g[sy][sx] = "S"
    g[ey][ex] = "E"
    return g


def gen_grid(r: random.Random) -> list[str]:
    out = ["1 2\nSE\n", "1 3\nS#E\n", "2 2\nS.\n.E", "3 3\nS..\n.#.\n..E\n", "1 1\nS\n", "2 2\nSS\n.E\n",
           "2 3\nS.E\n..\n", "2 2\nS.\n", "2 2\nS.\n.X\n", "2 2\nS.\n.E\nextra junk\n", "3 4\nS#..\n.#.#\n...E\n",
           "2 2\nE.\n.S\n", "1 5\nS...E", "2 2\nS \n.E\n", "1 2\nES\n"]
    for h, w, wall in [(5, 5, 0.2), (10, 30, 0.3), (50, 50, 0.35), (100, 100, 0.4), (300, 300, 0.25), (300, 300, 0.0),
                       (1, 300, 0.0), (300, 1, 0.0), (20, 20, 0.6)]:
        g = _grid(r, h, w, wall)
        out.append(f"{h} {w}\n" + "".join("".join(row) + "\n" for row in g))
    # a long snake corridor
    h, w = 41, 41
    g = [["#"] * w for _ in range(h)]
    for y in range(0, h, 2):
        for x in range(w):
            g[y][x] = "."
        if y + 1 < h:
            g[y + 1][w - 1 if (y // 2) % 2 == 0 else 0] = "."
    g[0][0] = "S"
    g[h - 1][w - 1 if ((h - 1) // 2) % 2 == 0 else 0] = "E"
    out.append(f"{h} {w}\n" + "".join("".join(row) + "\n" for row in g))
    return out


# ---------------------------------------------------------------------- ini
SPEC_INI = """\
Parse an INI-style config, then answer queries about it.

Input: config lines, then optionally a line that is exactly `---`, then query
lines. Without a `---` line every line is config and nothing is printed unless
the config is invalid.

Config lines (whitespace means spaces and tabs; "trim" removes it from both ends):
- a line that is empty or only whitespace: skip;
- a comment: after leading whitespace, the first character is `;` or `#`: skip;
- a section header: the trimmed line is `[name]`; the name inside the brackets is
  also trimmed;
- an entry: the trimmed line contains `=`; the key is the text before the first
  `=`, trimmed; the value is the text after it, trimmed (it may be empty and may
  contain more `=` characters).

Names (section names and keys) must be one or more characters from A-Z, a-z,
0-9, `_`, `.` and `-`. The config is invalid at the first line that is none of
the above, has an invalid name, or is an entry before any section header.
Then print only `ERR <n>` (n = 1-based line number of that line, counting every
input line) and nothing else.

A section header that repeats an earlier one continues the same section. A key
that repeats in a section replaces the earlier value.

Each query line is one of (always well-formed, tokens separated by one space):
- `GET <section> <key>`: print the value, or `MISSING` if there is no such
  section or key (print an empty line for an empty value);
- `KEYS <section>`: print the section's keys sorted by byte value, separated by
  single spaces, or `MISSING` if there is no such section; a section with no
  keys prints `(none)`.
"""


def ref_ini(inp: str) -> str:
    lines = inp.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    name_ok = re.compile(r"[A-Za-z0-9_.\-]+")
    secs: dict[str, dict[str, str]] = {}
    cur = None
    qstart = None
    for i, raw in enumerate(lines, 1):
        if raw == "---":
            qstart = i
            break
        t = raw.strip(" \t")
        if t == "" or t[0] in ";#":
            continue
        if t.startswith("[") and t.endswith("]") and len(t) >= 2:
            nm = t[1:-1].strip(" \t")
            if not name_ok.fullmatch(nm):
                return f"ERR {i}\n"
            cur = nm
            secs.setdefault(nm, {})
            continue
        if "=" in t:
            k, v = t.split("=", 1)
            k = k.strip(" \t")
            if cur is None or not name_ok.fullmatch(k):
                return f"ERR {i}\n"
            secs[cur][k] = v.strip(" \t")
            continue
        return f"ERR {i}\n"
    out = []
    if qstart is not None:
        for q in lines[qstart:]:
            parts = q.split(" ")
            if parts[0] == "GET":
                sec = secs.get(parts[1])
                out.append("MISSING" if sec is None or parts[2] not in sec else sec[parts[2]])
            elif parts[0] == "KEYS":
                sec = secs.get(parts[1])
                out.append("MISSING" if sec is None else (" ".join(sorted(sec)) if sec else "(none)"))
    return "".join(x + "\n" for x in out)


def gen_ini(r: random.Random) -> list[str]:
    out = [
        "[a]\nx = 1\n---\nGET a x\nGET a y\nGET b x\nKEYS a\nKEYS b\n",
        "x = 1\n[a]\n---\nGET a x\n",
        "[a]\nx=1\nx = 2\n[b]\n[a]\ny = 3=4\n---\nGET a x\nGET a y\nKEYS a\nKEYS b\n",
        "; c\n  # c\n\n \t\n[  sp  ]\n  k\t=\tv v  \n---\nGET sp k\nKEYS sp\n",
        "[a]\nempty =\n---\nGET a empty\nKEYS a\n",
        "[a b]\nx=1\n", "[]\n", "[a]\njunk line\n", "[a]\n=5\n", "[a]\nk!=5\n", "[a]\nk=1\n",
        "[a]\n[x]y\n", "[ok]\n[ ]\n", "[a]\nk = v\n---\n", "---\nGET a b\n", "[a]\n  [b]  \nk=1\n---\nKEYS b\nKEYS a\n",
        "[a]\nk = v ; not a comment\n---\nGET a k\n", "[A]\nk=1\n---\nGET a k\nGET A k\n",
        "[a.b-c_d]\nx.y = z\n---\nGET a.b-c_d x.y\n", "[a]\n#x = 1\n;y=2\n---\nKEYS a\n",
        "[a]\nk\n", "[a]\n[b\n", "[a]\nk=1\n\n---\nGET a k\nKEYS zz\n",
    ]
    names = ["alpha", "beta", "g", "x.y", "k-1", "K_2", "m"]
    for _ in range(12):
        lines = []
        for _ in range(r.randint(1, 40)):
            c = r.random()
            if c < 0.15:
                lines.append(f"{r.choice(['', ' ', chr(9)])}[{r.choice(['', ' '])}{r.choice(names)}{r.choice(['', ' '])}]")
            elif c < 0.7:
                lines.append(f"{r.choice(['', ' '])}{r.choice(names)}{r.choice(['', ' '])}={r.choice(['', ' '])}{r.choice(['1', 'v', 'a=b', '', 'hello world'])}")
            elif c < 0.8:
                lines.append(r.choice(["; comment", "# x = y", "", "   "]))
            elif c < 0.85:
                lines.append(r.choice(["bad line", "[a b]", "=v", "k$=1"]))
            else:
                lines.append(f"{r.choice(names)} = {r.randint(0, 99)}")
        if not lines[0].strip().startswith("["):
            lines.insert(0, f"[{r.choice(names)}]")
        qs = []
        for _ in range(r.randint(1, 15)):
            if r.random() < 0.6:
                qs.append(f"GET {r.choice(names + ['zz'])} {r.choice(names + ['zz'])}")
            else:
                qs.append(f"KEYS {r.choice(names + ['zz'])}")
        out.append("\n".join(lines) + "\n---\n" + "\n".join(qs) + "\n")
    return out


# ------------------------------------------------------------------- tokens
SPEC_TOKENS = """\
Tokenize lines of a tiny language. Each input line is tokenized on its own;
skip lines that are empty or contain only spaces and tabs.

Tokens, scanned left to right (spaces and tabs between tokens are skipped):
- ID: an ASCII letter (A-Z, a-z) or `_`, then any ASCII letters, digits (0-9)
  and `_`.
- INT: one or more digits 0-9. If the digits are immediately followed by an
  ASCII letter or `_`, that is an error at the first digit's column.
- STR: `"`, then characters up to the closing `"`. Inside, a backslash must be
  followed by one of `"`, `\\`, `n` or `t` (an escape); any other character after
  a backslash is an error at the backslash's column. A missing closing quote is
  an error at the opening quote's column.
- OP: the longest match among `==` `!=` `<=` `>=` `&&` `||` and the single
  characters `+ - * / < > = ! ( ) { } ;`.
- Any other character is an error at its column.

Columns are 1-based. For each line print either the tokens as `KIND:text`
separated by single spaces, where text is the token's exact source text (for
STR including its quotes and escapes as written), or `ERR <column>` for the
first error on the line.
"""

_TK_OPS2 = ["==", "!=", "<=", ">=", "&&", "||"]


def ref_tokens(inp: str) -> str:
    out = []
    for line in inp.split("\n"):
        if line.strip(" \t") == "":
            continue
        toks = []
        i = 0
        err = None
        n = len(line)
        while i < n:
            ch = line[i]
            if ch in " \t":
                i += 1
            elif ch.isascii() and (ch.isalpha() or ch == "_"):
                j = i + 1
                while j < n and line[j].isascii() and (line[j].isalnum() or line[j] == "_"):
                    j += 1
                toks.append("ID:" + line[i:j])
                i = j
            elif ch in "0123456789":
                j = i + 1
                while j < n and line[j] in "0123456789":
                    j += 1
                if j < n and line[j].isascii() and (line[j].isalpha() or line[j] == "_"):
                    err = i + 1
                    break
                toks.append("INT:" + line[i:j])
                i = j
            elif ch == '"':
                j = i + 1
                closed = False
                while j < n:
                    if line[j] == "\\":
                        if j + 1 < n and line[j + 1] in '"\\nt':
                            j += 2
                            continue
                        err = j + 1
                        break
                    if line[j] == '"':
                        closed = True
                        break
                    j += 1
                if err is not None:
                    break
                if not closed:
                    err = i + 1
                    break
                toks.append("STR:" + line[i:j + 1])
                i = j + 1
            elif line[i:i + 2] in _TK_OPS2:
                toks.append("OP:" + line[i:i + 2])
                i += 2
            elif ch in "+-*/<>=!(){};":
                toks.append("OP:" + ch)
                i += 1
            else:
                err = i + 1
                break
        out.append(f"ERR {err}" if err is not None else " ".join(toks))
    return "".join(x + "\n" for x in out)


def gen_tokens(r: random.Random) -> list[str]:
    fixed = ['x = 12 + y;', 'if (a<=b && !c) { return "hi\\n"; }', '12ab', '"unterminated', '"bad \\q escape"',
             'a @ b', '   ', '_x9 == 0', 'x=-1', '"a\\"b" "\\\\"', '<<=>=', '|| | &', '"" ""', '007 x',
             '\t\tfoo\tbar', 'a.b', '"tab\\t" 3', '!==', 'x$', '9_', 'é']
    out = ["\n".join(fixed[:10]) + "\n", "\n".join(fixed[10:]) + "\n\n"]
    pieces = ["foo", "_b2", "x", "42", "0", '"s"', '"a b"', '"e\\n"', "==", "!=", "<=", ">=", "&&", "||", "+", "-",
              "*", "/", "<", ">", "=", "!", "(", ")", "{", "}", ";"]
    bad = ["@", "#", "$", "1a", '"oops', '"\\x"', "&", "|", "."]
    for _ in range(25):
        lines = []
        for _ in range(r.randint(1, 15)):
            toks = [r.choice(pieces) for _ in range(r.randint(1, 15))]
            if r.random() < 0.3:
                toks.insert(r.randrange(len(toks) + 1), r.choice(bad))
            sep = [r.choice(["", " ", "  ", "\t"]) for _ in toks]
            lines.append("".join(t + s for t, s in zip(toks, sep)))
        out.append("\n".join(lines) + "\n")
    return out


# -------------------------------------------------------------------- sched
SPEC_SCHED = """\
Simulate a priority scheduler. Read commands, one per line (skip empty lines;
tokens separated by single spaces; always well-formed; at most 20000 commands),
and print one line per command.

- `ADD name p`: add a waiting task named name with priority p (an integer,
  |p| <= 10^9). Print `OK`, or `ERR` if a task with that name is already waiting.
- `RUN`: remove the waiting task with the highest priority and print its name;
  among equal priorities the one that became eligible earliest wins (see BOOST).
  Print `IDLE` if nothing is waiting.
- `PEEK`: print the name RUN would remove, without removing it, or `IDLE`.
- `BOOST name d`: add d (an integer, |d| <= 2*10^9) to a waiting task's
  priority. The task then counts as eligible now, i.e. after every task already
  waiting, for ties. Print `OK`, or `ERR` if no task with that name is waiting.
- `COUNT`: print the number of waiting tasks.

Priorities can grow well beyond 32-bit range through repeated BOOSTs. A name
that has been RUN may be ADDed again.
"""


def ref_sched(inp: str) -> str:
    import heapq
    heap: list = []
    live: dict[str, tuple[int, int]] = {}
    seq = 0
    out = []

    def top():
        while heap:
            p, s, nm = heap[0]
            if live.get(nm) == (-p, s):
                return nm
            heapq.heappop(heap)
        return None

    for line in inp.split("\n"):
        if not line:
            continue
        t = line.split(" ")
        if t[0] == "ADD":
            if t[1] in live:
                out.append("ERR")
            else:
                seq += 1
                live[t[1]] = (int(t[2]), seq)
                heapq.heappush(heap, (-int(t[2]), seq, t[1]))
                out.append("OK")
        elif t[0] in ("RUN", "PEEK"):
            nm = top()
            if nm is None:
                out.append("IDLE")
            else:
                out.append(nm)
                if t[0] == "RUN":
                    heapq.heappop(heap)
                    del live[nm]
        elif t[0] == "BOOST":
            if t[1] not in live:
                out.append("ERR")
            else:
                seq += 1
                p = live[t[1]][0] + int(t[2])
                live[t[1]] = (p, seq)
                heapq.heappush(heap, (-p, seq, t[1]))
                out.append("OK")
        elif t[0] == "COUNT":
            out.append(str(len(live)))
    return "".join(x + "\n" for x in out)


def gen_sched(r: random.Random) -> list[str]:
    out = ["RUN\nPEEK\nCOUNT\n", "ADD a 1\nADD b 1\nRUN\nRUN\nRUN\n", "ADD a 1\nADD a 2\nRUN\nADD a 3\nCOUNT\n",
           "ADD a 5\nADD b 5\nBOOST a 0\nRUN\n", "ADD a 1\nADD b 2\nBOOST a 1\nPEEK\nBOOST b -2\nRUN\nRUN\n",
           "BOOST x 1\nADD x -1000000000\nBOOST x -2000000000\nPEEK\nCOUNT\n",
           "ADD a 1000000000\n" + "BOOST a 2000000000\n" * 5 + "ADD b 1000000000\nRUN\n",
           "ADD big 2000000000\n", "ADD a 1\n\nRUN\n"]
    names = [f"t{i}" for i in range(30)]
    for n in [50, 500, 5000, 20000]:
        cmds = []
        for _ in range(n):
            c = r.random()
            if c < 0.4:
                cmds.append(f"ADD {r.choice(names)} {r.choice([r.randint(-10, 10), r.randint(-10**9, 10**9)])}")
            elif c < 0.6:
                cmds.append("RUN")
            elif c < 0.7:
                cmds.append("PEEK")
            elif c < 0.95:
                cmds.append(f"BOOST {r.choice(names)} {r.choice([r.randint(-3, 3), r.randint(-2 * 10**9, 2 * 10**9)])}")
            else:
                cmds.append("COUNT")
        out.append("\n".join(cmds) + "\n")
    cmds = [f"ADD n{i} 1000000000" for i in range(1000)] + [f"BOOST n{i % 1000} 2000000000" for i in range(5000)]
    cmds += ["RUN"] * 1001
    out.append("\n".join(cmds) + "\n")
    return out


# ---------------------------------------------------------------- unionfind
SPEC_UNIONFIND = """\
Answer connectivity queries on N elements numbered 1 to N.

Input: the first line is N (1 <= N <= 200000). Each following non-empty line is
a command (tokens separated by single spaces; the operands are decimal integers
that fit in 64-bit signed integers):
- `U a b`: join the groups of a and b. Print nothing.
- `Q a b`: print `YES` if a and b are in the same group, else `NO`.
- `S a`: print the size of a's group.
- `C`: print the number of groups.

If an operand is not between 1 and N, print `ERR` for that command (a `U` with a
bad operand prints `ERR` and joins nothing) and continue. At most 300000
commands.
"""


def ref_unionfind(inp: str) -> str:
    lines = inp.split("\n")
    n = int(lines[0])
    par = list(range(n + 1))
    size = [1] * (n + 1)
    groups = n

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    out = []
    for line in lines[1:]:
        if not line:
            continue
        t = line.split(" ")
        args = [int(x) for x in t[1:]]
        if any(a < 1 or a > n for a in args):
            out.append("ERR")
            continue
        if t[0] == "U":
            a, b = find(args[0]), find(args[1])
            if a != b:
                if size[a] < size[b]:
                    a, b = b, a
                par[b] = a
                size[a] += size[b]
                groups -= 1
        elif t[0] == "Q":
            out.append("YES" if find(args[0]) == find(args[1]) else "NO")
        elif t[0] == "S":
            out.append(str(size[find(args[0])]))
        elif t[0] == "C":
            out.append(str(groups))
    return "".join(x + "\n" for x in out)


def gen_unionfind(r: random.Random) -> list[str]:
    out = ["1\nC\nS 1\nQ 1 1\n", "3\nU 1 2\nQ 1 2\nQ 1 3\nC\nS 2\n", "2\nU 1 3\nQ 0 1\nS 3\nC\n",
           "5\nU 1 2\nU 2 1\nU 3 4\nU 4 5\nU 1 5\nC\nS 3\n", "4\nS -1\nQ 1 9223372036854775807\n",
           "3\n\nU 1 2\n\nC\n"]
    for n, m in [(10, 30), (100, 300), (1000, 5000), (200000, 300000), (5, 1000)]:
        cmds = []
        for _ in range(m):
            c = r.random()
            pick = lambda: r.randint(1, n) if r.random() > 0.03 else r.choice([0, n + 1, -5, 10**12])  # noqa: E731
            if c < 0.5:
                cmds.append(f"U {pick()} {pick()}")
            elif c < 0.8:
                cmds.append(f"Q {pick()} {pick()}")
            elif c < 0.95:
                cmds.append(f"S {pick()}")
            else:
                cmds.append("C")
        out.append(f"{n}\n" + "\n".join(cmds) + "\n")
    # a long chain
    n = 100000
    out.append(f"{n}\n" + "\n".join(f"U {i} {i + 1}" for i in range(1, n)) + f"\nC\nS 1\nQ 1 {n}\n")
    return out


# ----------------------------------------------------------------- baseconv
SPEC_BASECONV = """\
Convert non-negative integers between bases. Each non-empty input line is
`F T D` (tokens separated by single spaces): convert D from base F to base T.

- F and T must each be a decimal integer from 2 to 36 written without sign or
  leading zeros; otherwise print `ERR`.
- D must be one or more digits valid in base F, using `0`-`9` then letters for
  10-35 (letters in either case; `a` and `A` both mean 10). Leading zeros are
  allowed. Otherwise print `ERR`.
- If the value of D is 2^64 or more, print `OVERFLOW`.
- Otherwise print the value in base T using `0`-`9` and lowercase letters, with
  no leading zeros (zero prints `0`).

Check F and T before D. If any digit of D is invalid, print `ERR` even if the
value would be 2^64 or more. A line that does not have exactly three tokens
prints `ERR`.
"""


def ref_baseconv(inp: str) -> str:
    out = []
    digs = "0123456789abcdefghijklmnopqrstuvwxyz"
    for line in inp.split("\n"):
        if line == "":
            continue
        t = line.split(" ")
        if len(t) != 3:
            out.append("ERR")
            continue
        f, to, d = t
        ok_base = lambda b: re.fullmatch(r"[1-9][0-9]*", b) is not None and 2 <= int(b) <= 36  # noqa: E731
        if not ok_base(f) or not ok_base(to):
            out.append("ERR")
            continue
        fb, tb = int(f), int(to)
        if d == "" or any(c.lower() not in digs[:fb] for c in d):
            out.append("ERR")
            continue
        v = int(d, fb)
        if v >= 2**64:
            out.append("OVERFLOW")
            continue
        if v == 0:
            out.append("0")
            continue
        s = ""
        while v:
            v, m = divmod(v, tb)
            s = digs[m] + s
        out.append(s)
    return "".join(x + "\n" for x in out)


def gen_baseconv(r: random.Random) -> list[str]:
    fixed = ["10 2 10", "2 10 1111", "16 10 ff", "16 10 FF", "10 16 255", "36 10 zz", "10 36 1295", "10 10 0",
             "10 2 000", "10 16 18446744073709551615", "10 16 18446744073709551616", "16 10 ffffffffffffffff",
             "16 10 10000000000000000", "2 10 " + "1" * 64, "2 10 1" + "0" * 64, "10 10 9007199254740993",
             "10 2 9007199254740993", "1 10 5", "37 10 5", "10 37 5", "010 2 5", "10 2 12a", "2 10 2", "10 2",
             "10 2 5 6", "36 2 Z", "8 10 777", "10 8 0008", "16 36 deadbeefcafebabe", "+10 2 5", "10 2 -5",
             "20 10 j", "20 10 k", "10 10 00000000000000000000000000000000001"]
    out = ["\n".join(fixed[:12]) + "\n", "\n".join(fixed[12:24]) + "\n", "\n".join(fixed[24:]) + "\n"]
    digs = "0123456789abcdefghijklmnopqrstuvwxyz"
    for _ in range(20):
        lines = []
        for _ in range(r.randint(1, 20)):
            fb, tb = r.randint(2, 36), r.randint(2, 36)
            v = r.choice([r.randint(0, 100), r.randint(0, 2**53), r.randint(2**53, 2**64 - 1), r.randint(2**64, 2**70)])
            s = ""
            x = v
            while True:
                x, m = divmod(x, fb)
                s = digs[m] + s
                if not x:
                    break
            s = "".join(c.upper() if r.random() < 0.3 else c for c in s)
            if r.random() < 0.1:
                s = s + digs[min(fb, 35)] if fb < 36 else s + "!"
            lines.append(f"{fb} {tb} {s}")
        out.append("\n".join(lines) + "\n")
    return out


SET3 = [
    Task("stats", SPEC_STATS, ref_stats, ["3\n-1\n\n4\n", "1\n2\nx\n"], gen_stats, ["numeric", "validation", "set3"]),
    Task("brackets", SPEC_BRACKETS, ref_brackets, ["a(b[c]d)e\n([)]\n{<\n"], gen_brackets, ["strings", "set3"]),
    Task("grid", SPEC_GRID, ref_grid, ["3 4\nS..#\n.#..\n...E\n", "2 2\nS#\n#E\n"], gen_grid, ["graphs", "validation", "set3"]),
    Task("ini", SPEC_INI, ref_ini, ["[db]\nhost = localhost\nport=5432\n; comment\n[db]\nport = 6543\n---\nGET db port\nKEYS db\nGET web host\n",
                                    "[a]\nkey value\n"], gen_ini, ["parsing", "validation", "set3"]),
    Task("tokens", SPEC_TOKENS, ref_tokens, ['x = 12 + y;\nif (a <= b) { s = "hi\\n"; }\nz = 3k\n'], gen_tokens,
         ["parsing", "set3"]),
    Task("sched", SPEC_SCHED, ref_sched, ["ADD a 5\nADD b 9\nADD c 9\nPEEK\nBOOST b 0\nRUN\nRUN\nCOUNT\nBOOST zz 1\n"],
         gen_sched, ["state", "numeric", "set3"]),
    Task("unionfind", SPEC_UNIONFIND, ref_unionfind, ["4\nU 1 2\nQ 1 2\nQ 1 3\nU 3 9\nS 2\nC\n"], gen_unionfind,
         ["graphs", "validation", "set3"]),
    Task("baseconv", SPEC_BASECONV, ref_baseconv, ["10 2 10\n16 10 Ff\n10 16 18446744073709551616\n2 10 102\n"],
         gen_baseconv, ["numeric", "validation", "set3"]),
]
TASKS = TASKS + SET3


def build() -> None:
    for t in TASKS:
        d = HERE / "cases" / t.name
        d.mkdir(parents=True, exist_ok=True)
        r = random.Random(f"agent-native-lang/{t.name}/v1")
        vis = [{"input": i, "output": t.ref(i)} for i in t.visible]
        hid = [{"input": i, "output": t.ref(i)} for i in t.gen(r)]
        (d / "visible.json").write_text(json.dumps(vis, indent=1))
        (d / "hidden.json").write_text(json.dumps(hid, indent=1))
        (d / "spec.md").write_text(t.spec)
        print(f"{t.name}: {len(vis)} visible, {len(hid)} hidden")


if __name__ == "__main__":
    build()
