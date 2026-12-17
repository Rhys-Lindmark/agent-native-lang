import sys

def is_valid_int_line(line: str) -> bool:
    """Check if line is a valid integer representation per spec."""
    # Empty lines are skipped (handled separately)
    if not line:
        return True  # will be skipped
    
    # Optional '-' followed by one or more decimal digits
    # No spaces, no '+', no other characters
    i = 0
    if line[0] == '-':
        i = 1
    # Must have at least one digit after optional minus
    if i >= len(line):
        return False
    # All remaining chars must be digits
    for j in range(i, len(line)):
        if not ('0' <= line[j] <= '9'):
            return False
    return True

def main():
    data = sys.stdin.read()
    
    # Split into lines; handle the case where last line may lack newline
    # We need to preserve empty lines as they appear
    # If data ends with \n, splitlines will not produce trailing empty string
    # But we want to count every line including potential empty ones between content
    
    # Let's manually parse lines from stdin content
    # Using split('\n') gives us all segments including empty ones
    # If input is "3\n-1\n\n4\n", split('\n') -> ['3', '-1', '', '4', '']
    # The last '' corresponds to nothing after final \n, which shouldn't be counted as a line
    # Actually, let's think carefully about what constitutes a "line"
    
    # According to typical conventions: each \n terminated sequence is a line.
    # A trailing \n means there's an empty line after it? No.
    # "a\nb\n" has two lines: "a" and "b". 
    # "a\nb" has two lines: "a" and "b" (last lacks newline).
    # "a\n\nb\n" has three lines: "a", "", "b".
    
    # Let me use a different approach: iterate through characters to extract lines properly.
    
    lines = []
    current = []
    for ch in data:
        if ch == '\n':
            lines.append(''.join(current))
            current = []
        else:
            current.append(ch)
    # After loop, if current is non-empty OR if data ended with something that wasn't just \n
    # Actually, if data is empty, lines should be empty.
    # If data ends without newline, the last segment is a line.
    if current or (data and not data.endswith('\n')):
        lines.append(''.join(current))
    elif data == '':
        pass  # no lines
    # Wait, this logic might add extra empty line. Let me reconsider.
    
    # Simpler: use splitlines behavior but careful
    # Python's str.splitlines() splits on line boundaries and does NOT include trailing empty strings
    # But we need to know about empty lines in the middle.
    # Actually splitlines handles empty lines correctly:
    # "a\n\nb".splitlines() -> ['a', '', 'b']
    # "a\n\nb\n".splitlines() -> ['a', '', 'b']
    # "".splitlines() -> []
    # "\n".splitlines() -> ['']
    # So splitlines seems right!
    
    lines = data.splitlines()
    
    # Now process each line, tracking line number (1-based)
    numbers = []
    for idx, line in enumerate(lines, start=1):
        # Check validity
        if line == '':
            # Skip empty lines
            continue
        
        if not is_valid_int_line(line):
            print(f"ERR {idx}")
            return
        
        # Parse the integer
        try:
            val = int(line)
        except ValueError:
            print(f"ERR {idx}")
            return
        
        # Check range
        if val < -1000000000 or val > 1000000000:
            print(f"ERR {idx}")
            return
        
        numbers.append(val)
    
    if not numbers:
        print("EMPTY")
        return
    
    total = sum(numbers)
    min_val = min(numbers)
    max_val = max(numbers)
    
    sorted_nums = sorted(numbers)
    n = len(sorted_nums)
    median_idx = (n - 1) // 2
    median_val = sorted_nums[median_idx]
    
    # Compute mean as reduced fraction
    # mean = total / n
    # Reduce by gcd
    import math
    g = math.gcd(abs(total), n)
    num = total // g
    den = n // g
    
    # Ensure sign is on numerator, denominator positive
    if den < 0:
        num = -num
        den = -den
    
    print(f"sum {total}")
    print(f"min {min_val} max {max_val}")
    print(f"median {median_val}")
    print(f"mean {num}/{den}")

if __name__ == '__main__':
    main()
