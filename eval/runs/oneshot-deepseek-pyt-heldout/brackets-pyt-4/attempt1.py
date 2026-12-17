import sys

OPEN = {'(': ')', '[': ']', '{': '}', '<': '>'}
CLOSE = {')': '(', ']': '[', '}': '{', '>': '<'}


def check_line(line):
    """Return (status, value) where status is 'OK' or 'ERR'."""
    stack = []  # list of (char, column)
    max_depth = 0
    for col, ch in enumerate(line, start=1):
        if ch in OPEN:
            stack.append((ch, col))
            if len(stack) > max_depth:
                max_depth = len(stack)
        elif ch in CLOSE:
            if not stack:
                return ('ERR', col)
            opener, _ = stack[-1]
            if CLOSE[ch] != opener:
                return ('ERR', col)
            stack.pop()
    if stack:
        # most recently opened still-unclosed opener
        return ('ERR', stack[-1][1])
    return ('OK', max_depth)


def solve(lines):
    out = []
    for line in lines:
        line = line.rstrip('\n').rstrip('\r')
        if line == '':
            continue
        status, value = check_line(line)
        out.append(f"{status} {value}")
    return out


def selftest():
    # Rule: empty lines skipped
    assert solve(['', '()']) == ['OK 1']
    assert solve([]) == []
    # Rule: OK with depth 0 when no brackets
    assert check_line('abc') == ('OK', 0)
    assert check_line('   ') == ('OK', 0)
    # Rule: simple matched pair
    assert check_line('()') == ('OK', 1)
    assert check_line('[]') == ('OK', 1)
    assert check_line('{}') == ('OK', 1)
    assert check_line('<>') == ('OK', 1)
    # Rule: nesting depth
    assert check_line('a(b[c]d)e') == ('OK', 2)
    assert check_line('([{<>}])') == ('OK', 4)
    # Rule: ignored characters
    assert check_line('a)b') == ('OK', 0)
    # Rule: mismatched closer -> column of closer
    assert check_line('([)]') == ('ERR', 3)
    assert check_line('(]') == ('ERR', 2)
    assert check_line('>') == ('ERR', 1)
    # Rule: closer with nothing open
    assert check_line('a)b') == ('OK', 0)
    assert check_line(')') == ('ERR', 1)
    assert check_line('a)') == ('ERR', 2)
    # Rule: leftover openers -> column of most recent unclosed
    assert check_line('{<') == ('ERR', 2)
    assert check_line('(') == ('ERR', 1)
    assert check_line('(((') == ('ERR', 3)
    assert check_line('([{') == ('ERR', 3)
    # Rule: unclosed after some closing
    assert check_line('(())(') == ('ERR', 5)
    assert check_line('((a)') == ('ERR', 1)
    # Rule: spaces are just characters
    assert check_line('( )') == ('OK', 1)
    assert check_line('( ') == ('ERR', 1)
    # Rule: multiple lines, skip empty
    assert solve(['a(b[c]d)e', '([)]', '{<', '', '  ']) == [
        'OK 2', 'ERR 3', 'ERR 2']
    # Rule: first error determines column
    assert check_line('(])(') == ('ERR', 2)


if __name__ == "__main__":
    data = sys.stdin.read().splitlines()
    result = solve(data)
    sys.stdout.write('\n'.join(result))
    if result:
        sys.stdout.write('\n')
