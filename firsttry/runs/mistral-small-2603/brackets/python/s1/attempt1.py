import sys

def check_brackets(line):
    stack = []
    max_depth = 0
    bracket_pairs = {')': '(', ']': '[', '}': '{', '>': '<'}
    opening_brackets = set(bracket_pairs.values())
    closing_brackets = set(bracket_pairs.keys())
    depth = 0

    for col, char in enumerate(line, 1):
        if char in opening_brackets:
            stack.append((char, col))
            depth += 1
            if depth > max_depth:
                max_depth = depth
        elif char in closing_brackets:
            if not stack:
                return f"ERR {col}"
            last_open, last_col = stack[-1]
            if last_open != bracket_pairs[char]:
                return f"ERR {col}"
            stack.pop()
            depth -= 1

    if stack:
        _, last_col = stack[-1]
        return f"ERR {last_col}"
    return f"OK {max_depth}"

def main():
    for line in sys.stdin:
        line = line.rstrip('\n')
        if not line:
            continue
        result = check_brackets(line)
        print(result)

if __name__ == "__main__":
    main()
