import sys

OPEN = "([{<"
CLOSE = ")]}>"
PAIR = {')': '(', ']': '[', '}': '{', '>': '<'}

def check(line):
    stack = []  # (char, col)
    max_depth = 0
    for i, ch in enumerate(line, 1):
        if ch in OPEN:
            stack.append((ch, i))
            if len(stack) > max_depth:
                max_depth = len(stack)
        elif ch in CLOSE:
            if not stack or stack[-1][0] != PAIR[ch]:
                return "ERR %d" % i
            stack.pop()
    if stack:
        return "ERR %d" % stack[-1][1]
    return "OK %d" % max_depth

def main():
    data = sys.stdin.read().split('\n')
    out = []
    for line in data:
        if line == '':
            continue
        out.append(check(line))
    sys.stdout.write('\n'.join(out) + ('\n' if out else ''))

main()
