import sys

def main():
    for line in sys.stdin:
        # Remove trailing newline characters but keep other whitespace
        line = line.rstrip('\n\r')
        
        # Skip completely empty lines
        if not line:
            continue
        
        stack = []  # Each element is (char, column)
        max_depth = 0
        error_col = None
        
        opening_brackets = {'(', '[', '{', '<'}
        closing_brackets = {')': '(', ']': '[', '}': '{', '>': '<'}
        
        for col, char in enumerate(line, start=1):
            if char in opening_brackets:
                stack.append((char, col))
                if len(stack) > max_depth:
                    max_depth = len(stack)
            elif char in closing_brackets:
                expected_open = closing_brackets[char]
                if not stack or stack[-1][0] != expected_open:
                    error_col = col
                    break
                else:
                    stack.pop()
        
        if error_col is not None:
            print(f"ERR {error_col}")
        elif stack:
            # The most recently opened unclosed bracket is at the top of the stack
            _, last_col = stack[-1]
            print(f"ERR {last_col}")
        else:
            print(f"OK {max_depth}")

if __name__ == "__main__":
    main()
