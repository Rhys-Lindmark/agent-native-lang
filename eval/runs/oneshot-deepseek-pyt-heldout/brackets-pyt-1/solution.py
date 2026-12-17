import sys


def check_line(line: str):
    """
    Check a single non-empty line for bracket balance.

    Returns (status, value) where status is 'OK' and value is depth,
    or status is 'ERR' and value is a 1-based column.
    """
    pairs = {')': '(', ']': '[', '}': '{', '>': '<'}
    openers = set('([{<')

    stack = []  # list of (char, column)

    for col, ch in enumerate(line, start=1):
        if ch in openers:
            stack.append((ch, col))
        elif ch in pairs:
            if not stack:
                return ('ERR', col)
            top, _ = stack[-1]
            if top != pairs[ch]:
                return ('ERR', col)
            stack.pop()

    if stack:
        # most recently opened still-unclosed opener
        return ('ERR', stack[-1][1])

    # maximum nesting depth
    depth = 0
    max_depth = 0
    for ch in line:
        if ch in openers:
            depth += 1
            if depth > max_depth:
                max_depth = depth
        elif ch in pairs:
            depth -= 1
    return ('OK', max_depth)


def process_input(stream):
    out = []
    for raw in stream:
        line = raw.rstrip('\n')
        # Skip completely empty lines
        if line == '':
            continue
        status, value = check_line(line)
        out.append(f"{status} {value}")
    return out


def selftest():
    # Rule: balanced line with nesting -> OK with max depth
    assert check_line("a(b[c]d)e") == ('OK', 2)

    # Rule: mismatched closing bracket -> ERR at that closing bracket's column
    assert check_line("([)]") == ('ERR', 3)

    # Rule: unclosed openers -> ERR at most recently opened still-unclosed one
    assert check_line("{<") == ('ERR', 2)

    # Rule: no brackets -> OK 0
    assert check_line("hello world") == ('OK', 0)

    # Rule: spaces only (not skipped since not empty)
    assert check_line("   ") == ('OK', 0)

    # Rule: closing bracket with nothing open -> ERR at its column
    assert check_line("a)b") == ('ERR', 2)
    assert check_line(")") == ('ERR', 1)

    # Rule: correct matching with multiple pairs
    assert check_line("()[]{}<>") == ('OK', 1)

    # Rule: deep nesting
    assert check_line("((((()))))") == ('OK', 5)

    # Rule: non-bracket chars ignored
    assert check_line("x(y)z") == ('OK', 1)

    # Rule: unmatched opener at end - most recent one
    assert check_line("([") == ('ERR', 2)
    # "([{}" -> after matching, only '(' at col 1 remains
    assert check_line("([{}") == ('ERR', 1)
    # "([{" -> all three remain, most recent is '{' at col 3
    assert check_line("([{") == ('ERR', 3)

    # Rule: mismatch detected before later unclosed openers
    assert check_line("(]") == ('ERR', 2)

    # Rule: error column is 1-based
    assert check_line("ab)") == ('ERR', 3)

    # Rule: '<' '>' work as brackets
    assert check_line("<a>") == ('OK', 1)
    assert check_line("<<>>") == ('OK', 2)
    assert check_line("<>") == ('OK', 1)
    assert check_line("><") == ('ERR', 1)

    # Combined: mismatch after nesting
    assert check_line("{[}]") == ('ERR', 3)

    # Depth resets but max is tracked
    assert check_line("()(())") == ('OK', 2)

    # Empty lines skipped in process_input
    assert process_input(["", "a(b)\n", "\n", "([)]\n", "{<\n"]) == [
        "OK 1", "ERR 3", "ERR 2"
    ]


if __name__ == "__main__":
    results = process_input(sys.stdin)
    sys.stdout.write("\n".join(results))
    if results:
        sys.stdout.write("\n")
