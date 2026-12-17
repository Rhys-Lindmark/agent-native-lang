import sys

def process_line(line):
    stack = []
    max_depth = 0
    bracket_pairs = {')': '(', ']': '[', '}': '{', '>': '<'}
    open_brackets = set(bracket_pairs.values())
    close_brackets = set(bracket_pairs.keys())

    for col, char in enumerate(line, start=1):
        if char in open_brackets:
            stack.append((char, col))
            max_depth = max(max_depth, len(stack))
        elif char in close_brackets:
            if not stack:
                return f"ERR {col}"
            last_open, last_col = stack.pop()
            if last_open != bracket_pairs[char]:
                return f"ERR {col}"

    if stack:
        _, col = stack[-1]
        return f"ERR {col}"
    return f"OK {max_depth}"

def main():
    for line in sys.stdin:
        stripped = line.rstrip('\n')
        if not stripped:
            continue
        result = process_line(stripped)
        print(result)

if __name__ == "__main__":
    main()
