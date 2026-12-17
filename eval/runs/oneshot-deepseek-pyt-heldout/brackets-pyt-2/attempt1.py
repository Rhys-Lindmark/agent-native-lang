import sys

OPENERS = "([{<"
CLOSERS = ")]}>"
MATCH = {')': '(', ']': '[', '}': '{', '>': '<'}


def check_line(line):
    stack = []  # list of (char, column)
    depth = 0
    max_depth = 0
    for col, ch in enumerate(line, start=1):
        if ch in OPENERS:
            stack.append((ch, col))
            depth += 1
            if depth > max_depth:
                max_depth = depth
        elif ch in CLOSERS:
            if not stack:
                return f"ERR {col}"
            opener, _ = stack[-1]
            if opener != MATCH[ch]:
                return f"ERR {col}"
            stack.pop()
            depth -= 1
    if stack:
        _, col = stack[-1]
        return f"ERR {col}"
    return f"OK {max_depth}"


def process(text):
    out = []
    for line in text.split('\n'):
        if line == "":
            continue
        out.append(check_line(line))
    return "\n".join(out)


def selftest():
    # Basic OK with depth
    assert check_line("a(b[c]d)e") == "OK 2"
    # Mismatched closing bracket
    assert check_line("([)]") == "ERR 3"
    # Unclosed opener reports its column
    assert check_line("{<") == "ERR 2"
    # No brackets at all -> OK 0
    assert check_line("hello world") == "OK 0"
    # Empty line would be skipped by process, but check_line on empty gives OK 0
    assert check_line("") == "OK 0"
    # Closing with nothing open
    assert check_line(")") == "ERR 1"
    assert check_line("abc]def") == "ERR 4"
    # Nested proper
    assert check_line("{[()]}") == "OK 3"
    assert check_line("<>") == "OK 1"
    # Unclosed multiple, report most recent
    assert check_line("([{") == "ERR 3"
    # First error wins even if later errors exist
    assert check_line("(]") == "ERR 2"
    # Ignore other characters including spaces
    assert check_line("a ( b ) c") == "OK 1"
    # Mismatch after some valid nesting
    assert check_line("(())]") == "ERR 5"
    # Deep nesting
    assert check_line("((((()))))") == "OK 5"
    # process skips empty lines
    assert process("a\n\nb") == "OK 0\nOK 0"
    # process example
    assert process("a(b[c]d)e\n([)]\n{<\n") == "OK 2\nERR 3\nERR 2"
    # Error column is 1-based including spaces
    assert check_line("  )") == "ERR 3"
    # Unclosed after valid closes: most recent unclosed
    assert check_line("()(") == "ERR 3"
    # Mixed brackets correct
    assert check_line("(<>)[]{}") == "OK 2"


if __name__ == "__main__":
    selftest()
    data = sys.stdin.read()
    result = process(data)
    if result:
        sys.stdout.write(result + "\n")
