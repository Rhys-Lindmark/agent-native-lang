import sys

OPEN = "([{<"
CLOSE = ")]}>"
MATCH = {")": "(", "]": "[", "}": "{", ">": "<"}


def check_line(line: str) -> str:
    """Return 'OK <d>' or 'ERR <c>' for one non-empty line."""
    stack = []  # list of (char, 1-based column)
    max_depth = 0
    for idx, ch in enumerate(line, start=1):
        if ch in OPEN:
            stack.append((ch, idx))
            if len(stack) > max_depth:
                max_depth = len(stack)
        elif ch in CLOSE:
            if not stack:
                return f"ERR {idx}"
            opener, _ = stack[-1]
            if opener != MATCH[ch]:
                return f"ERR {idx}"
            stack.pop()
    if stack:
        # most recently opened still-unclosed opener
        return f"ERR {stack[-1][1]}"
    return f"OK {max_depth}"


def selftest() -> None:
    # Rule: empty lines are skipped (handled by main); check_line expects non-empty.
    # Rule: OK with depth 0 when no brackets
    assert check_line("hello world") == "OK 0"
    # Rule: OK with correct nesting and depth
    assert check_line("a(b[c]d)e") == "OK 2"
    assert check_line("()") == "OK 1"
    assert check_line("()[]{}<>") == "OK 1"
    assert check_line("((()))") == "OK 3"
    assert check_line("([{<>}])") == "OK 4"
    # Rule: other characters ignored
    assert check_line("a)b(c") == "ERR 2"  # ')' mismatched with nothing open
    assert check_line("(a)b") == "OK 1"
    assert check_line("x[y]z{w}") == "OK 1"
    # Rule: first mismatched closing bracket reported with its column
    assert check_line("([)]") == "ERR 3"
    assert check_line("(]") == "ERR 2"
    assert check_line("{[}]") == "ERR 3"
    assert check_line("((]") == "ERR 3"
    # Rule: closing bracket with nothing open
    assert check_line(")") == "ERR 1"
    assert check_line("abc)def") == "ERR 4"
    assert check_line("(())]") == "ERR 5"
    # Rule: unclosed openers -> column of most recently opened still-unclosed
    assert check_line("{<") == "ERR 2"
    assert check_line("(") == "ERR 1"
    assert check_line("(((") == "ERR 3"
    assert check_line("([{") == "ERR 3"
    assert check_line("a(b[c") == "ERR 4"
    assert check_line("(<>)(") == "ERR 5"
    # Rule: depth counts max nesting, not total brackets
    assert check_line("()()()") == "OK 1"
    assert check_line("([])[]") == "OK 2"
    assert check_line("([][])") == "OK 2"
    # Rule: spaces are ordinary ignored characters
    assert check_line("( )") == "OK 1"
    assert check_line(" [ ] ") == "OK 1"
    assert check_line("( [ ) ]") == "ERR 5"
    # Rule: mismatched close inside deeper nesting reports that close column
    assert check_line("{[()]") == "ERR 5"
    assert check_line("{[()]}") == "OK 3"
    # Rule: mixed correct nesting
    assert check_line("<a{b[c(d)e]f}g>") == "OK 4"
    # Rule: first error wins even if later errors exist
    assert check_line(")](") == "ERR 1"
    assert check_line("(](") == "ERR 2"


def main() -> None:
    out = []
    for raw in sys.stdin:
        line = raw.rstrip("\n")
        if line == "":
            continue
        out.append(check_line(line))
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    selftest()
    main()
