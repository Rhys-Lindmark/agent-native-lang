import sys

def solve():
    # Map of closing brackets to their corresponding opening brackets
    pairs = {')': '(', ']': '[', '}': '{', '>': '<'}
    openers = set(pairs.values())
    closers = set(pairs.keys())

    # Read from stdin line by line
    for line in sys.stdin:
        # Remove trailing newline characters
        line = line.rstrip('\n\r')
        
        # Skip completely empty lines
        if not line:
            continue
        
        stack = [] # Stores tuples of (character, column)
        max_depth = 0
        error_col = None
        
        # Process each character with its 1-based column index
        for col, char in enumerate(line, 1):
            if char in openers:
                stack.append((char, col))
                # Update maximum nesting depth
                current_depth = len(stack)
                if current_depth > max_depth:
                    max_depth = current_depth
            elif char in closers:
                if not stack or stack[-1][0] != pairs[char]:
                    # Found a closing bracket that doesn't match the last opener
                    # or there are no open brackets.
                    error_col = col
                    break
                else:
                    # Correct match, pop the opener from the stack
                    stack.pop()
        
        if error_col is not None:
            # Case 1: Mismatched or unexpected closing bracket
            print(f"ERR {error_col}")
        elif stack:
            # Case 2: Scanning ended with unclosed openers.
            # The error column is the column of the most recently opened one.
            last_opener_col = stack[-1][1]
            print(f"ERR {last_opener_col}")
        else:
            # Case 3: Everything balanced
            print(f"OK {max_depth}")

if __name__ == "__main__":
    solve()
