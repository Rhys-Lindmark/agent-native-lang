import sys

OPENERS = "([{<"
CLOSERS = ")]}>"
MATCH = {')': '(', ']': '[', '}': '{', '>': '<'}


def check_line(line):
    """Return ('OK', depth) or ('ERR', column)."""
    stack = []  # list of (char, column)
    max_depth = 0
    for col, ch in enumerate(line, start=1):
        if ch in OPENERS:
            stack.append((ch, col))
            if len(stack) > max_depth:
                max_depth = len(stack)
        elif ch in CLOSERS:
            if not stack:
                return ('ERR', col)
            top, _ = stack[-1]
            if top != MATCH[ch]:
                return ('ERR', col)
            stack.pop()
    if stack:
        return ('ERR', stack[-1][1])
    return ('OK', max_depth)


def process(lines):
    out = []
    for raw in lines:
        line = raw.rstrip('\n')
        if line == '':
            continue
        kind, val = check_line(line)
        out.append(f"{kind} {val}")
    return out


def selftest():
    # Basic OK, depth
    assert check_line("a(b[c]d)e") == ('OK', 2)
    # Mismatch at closing bracket column
    assert check_line("([)]") == ('ERR', 3)
    # Unclosed opener at end
    assert check_line("{<") == ('ERR', 2)
    # No brackets -> OK 0
    assert check_line("hello world") == ('OK', 0)
    # Empty-ish spaces only -> OK 0
    assert check_line("   ") == ('OK', 0)
    # Closing with nothing open
    assert check_line(")") == ('ERR', 1)
    assert check_line("ab]cd") == ('ERR', 3)
    # Nested correct
    assert check_line("{[()]}") == ('OK', 3)
    assert check_line("<>") == ('OK', 1)
    # Mismatch deeper: opener < then ) at col 2
    assert check_line("<)") == ('ERR', 2)
    # Multiple unclosed, report most recent
    assert check_line("([{") == ('ERR', 3)
    # Mixed mismatch first error wins
    assert check_line("(]") == ('ERR', 2)
    # Ignore non-bracket chars including spaces
    assert check_line(" ( a ) ") == ('OK', 1)
    # Deep nesting depth
    assert check_line("((((()))))") == ('OK', 5)
    # Closing mismatch after valid nesting
    assert check_line("(())]") == ('ERR', 5)
    # Unclosed after some closed
    assert check_line("()(") == ('ERR', 3)
    # process skips empty lines
    assert process(["", "()", "", "("]) == ["OK 1", "ERR 1"]
    # process preserves spaces-only lines (not empty)
    assert process(["   "]) == ["OK 0"]


if __name__ == "__main__":
    selftest()
    data = sys.stdin.read().splitlines()
    for line in process(data):
        sys.stdout.write(line + "\n")
