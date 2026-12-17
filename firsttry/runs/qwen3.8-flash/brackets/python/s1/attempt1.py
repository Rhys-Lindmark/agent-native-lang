import sys

def main():
    for line in sys.stdin:
        # Remove trailing newline/carriage return but keep other characters
        line = line.rstrip('\n\r')
        
        # Skip completely empty lines
        if not line:
            continue
        
        stack = []  # Each element is (char, column)
        max_depth = 0
        error_col = None
        
        matching_close = {
            ')': '(',
            ']': '[',
            '}': '{',
            '>': '<'
        }
        
        opening_brackets = set('([{<')
        closing_brackets = set(')]}>')
        
        for i, ch in enumerate(line):
            col = i + 1  # 1-based column
            
            if ch in opening_brackets:
                stack.append((ch, col))
                if len(stack) > max_depth:
                    max_depth = len(stack)
            elif ch in closing_brackets:
                expected_open = matching_close[ch]
                if not stack or stack[-1][0] != expected_open:
                    error_col = col
                    break
                else:
                    stack.pop()
        
        if error_col is not None:
            print(f"ERR {error_col}")
        elif stack:
            # There are unclosed openers; report the most recently opened one still unclosed
            # The top of the stack is the most recent unclosed opener
            _, col = stack[-1]
            print(f"ERR {col}")
        else:
            print(f"OK {max_depth}")

if __name__ == "__main__":
    main()
