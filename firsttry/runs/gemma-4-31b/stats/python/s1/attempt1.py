import sys
from math import gcd

def solve():
    # Read all lines from stdin
    try:
        lines = sys.stdin.readlines()
    except EOFError:
        lines = []

    numbers = []
    
    for i, line in enumerate(lines, 1):
        # Remove trailing newline characters only
        stripped = line.rstrip('\r\n')
        
        if not stripped:
            continue
            
        # Validate format: optional '-' followed by one or more digits
        # No spaces, no '+', no decimals
        is_valid_format = False
        if stripped.isdigit():
            is_valid_format = True
        elif stripped.startswith('-') and stripped[1:].isdigit() and len(stripped) > 1:
            is_valid_format = True
            
        if not is_valid_format:
            print(f"ERR {i}")
            return

        # Validate value range
        try:
            val = int(stripped)
            if not (-1000000000 <= val <= 1000000000):
                print(f"ERR {i}")
                return
            numbers.append(val)
        except ValueError:
            print(f"ERR {i}")
            return

    if not numbers:
        print("EMPTY")
        return

    # Calculations
    numbers.sort()
    total_sum = sum(numbers)
    min_val = numbers[0]
    max_val = numbers[-1]
    
    # Median: (count - 1) // 2
    median_idx = (len(numbers) - 1) // 2
    median = numbers[median_idx]
    
    # Mean as reduced fraction
    # mean = sum / count
    p = total_sum
    q = len(numbers)
    
    common = gcd(p, q)
    p //= common
    q //= common
    
    # Ensure q is positive (gcd is always >= 0, but we ensure q >= 1)
    if q < 0:
        p = -p
        q = -q

    print(f"sum {total_sum}")
    print(f"min {min_val} max {max_val}")
    print(f"median {median}")
    print(f"mean {p}/{q}")

if __name__ == "__main__":
    solve()
