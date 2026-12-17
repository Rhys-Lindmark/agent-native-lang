import sys
from fractions import Fraction

def is_valid_integer_line(line: str) -> bool:
    """Check if the line is a valid integer format (without checking range)."""
    # Empty lines are skipped, not invalid
    if line == "":
        return True  # Will be handled separately
    
    # Check for optional '-' followed by one or more digits
    i = 0
    if line[0] == '-':
        i = 1
    
    # Must have at least one digit after optional minus
    if i >= len(line):
        return False
    
    # All remaining characters must be digits
    for c in line[i:]:
        if c < '0' or c > '9':
            return False
    
    return True

def main():
    input_data = sys.stdin.read()
    
    # Split into lines. The last line may lack newline.
    # We need to handle each line properly.
    # Using splitlines() handles \r\n, \n, etc., but we need to preserve empty lines.
    # Let's use split('\n') and handle carefully.
    
    # Actually, let's read lines from stdin directly to get proper line counting
    # But we already read all data. Let's split by newlines.
    
    # To correctly count lines including the possibility that the last line has no newline:
    # If input_data ends with '\n', then splitlines gives correct number of lines.
    # If not, we still want to treat it as having that many lines.
    
    # Better approach: use splitlines which doesn't include trailing empty string for final newline
    # But we need to know if there was a final newline...
    
    # Actually, the simplest robust way: process line by line using sys.stdin.readlines()
    # But we already consumed stdin. Let me restructure.
    
    # Let's just re-read approach won't work since stdin is consumed.
    # Use the fact that splitlines() on "a\nb\n" gives ['a','b'] and on "a\nb" gives ['a','b']
    # Both represent 2 lines. Good.
    
    lines = input_data.splitlines()
    
    numbers = []
    error_line = None
    
    for idx, line in enumerate(lines):
        line_num = idx + 1
        
        # Skip empty lines
        if line == "":
            continue
        
        # Check validity of format
        if not is_valid_integer_line(line):
            error_line = line_num
            break
        
        # Parse the value
        try:
            val = int(line)
        except ValueError:
            error_line = line_num
            break
        
        # Check range
        if val < -1000000000 or val > 1000000000:
            error_line = line_num
            break
        
        numbers.append(val)
    
    # If we broke due to error, print ERR
    if error_line is not None:
        print(f"ERR {error_line}")
        return
    
    # No integers found
    if len(numbers) == 0:
        print("EMPTY")
        return
    
    # Compute statistics
    total_sum = sum(numbers)
    min_val = min(numbers)
    max_val = max(numbers)
    
    sorted_nums = sorted(numbers)
    n = len(sorted_nums)
    median_idx = (n - 1) // 2
    median_val = sorted_nums[median_idx]
    
    # Mean as reduced fraction
    mean_frac = Fraction(total_sum, n)
    p = mean_frac.numerator
    q = mean_frac.denominator
    
    print(f"sum {total_sum}")
    print(f"min {min_val} max {max_val}")
    print(f"median {median_val}")
    print(f"mean {p}/{q}")

if __name__ == "__main__":
    main()
