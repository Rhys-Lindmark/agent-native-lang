import sys


def check(line):
    stack = []  # (char, column)
    depth = 0
    max_depth = 0
    pairs = {')': '(', ']': '[', '}': '{', '>': '<'}
    openers = set('([{<')

    for col, ch in enumerate(line, start=1):
        if ch in openers:
            stack.append((ch, col))
            d = len(stack)
            if d > max_depth:
                max_depth = d
        elif ch in pairs:
            if not stack or stack[-1][0] != pairs[ch]:
                return f"ERR {col}"
            stack.pop()

    if stack:
        return f"ERR {stack[-1][1]}"
    return f"OK {max_depth}"


def main():
    for raw in sys.stdin:
        line = raw.rstrip('\n')
        if line == '':
            continue
        sys.stdout.write(check(line) + '\n')


if __name__ == '__main__':
    main()
