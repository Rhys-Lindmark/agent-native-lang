import sys

def solve():
    # Mapping of closing brackets to their corresponding opening brackets
    pairs = {')': '(', ']': '[', '}': '{', '>': '<'}
    openers = set(pairs.values())
    closers = set(pairs.keys())

    # Read from stdin line by line
    for line in sys.stdin:
        # Remove trailing newline characters but keep leading/trailing spaces
        line = line.rstrip('\n\r')
        
        # Skip completely empty lines
        if not line:
            continue

        stack = [] # Stores tuples of (bracket_char, column_index)
        max_depth = 0
        error_col = None

        for i, char in enumerate(line):
            col = i + 1
            if char in openers:
                stack.append((char, col))
                # Update maximum nesting depth
                max_depth = max(max_depth, len(stack))
            elif char in closers:
                # Check if the stack is empty or the top doesn't match
                if not stack or stack[-1][0] != pairs[char]:
                    error_col = col
                    break
                else:
                    stack.pop()

        if error_col is not None:
            # Case 1: Mismatched closing bracket found during scan
            print(f"ERR {error_col}")
        elif stack:
            # Case 2: Scan ended but some openers remain unclosed
            # The error column is the column of the most recently opened bracket
            last_opener_col = stack[-1][1]
            print(f"ERR {last_opener_col}")
        else:
            # Case 3: All brackets matched correctly
            print(f"OK {max_depth}")

if __name__ == "__main__":
    solve()
