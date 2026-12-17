import sys
from math import gcd

def solve():
    lines = sys.stdin.readlines()
    numbers = []
    
    for i, line in enumerate(lines, 1):
        # Remove trailing newline/carriage return
        content = line.rstrip('\r\n')
        
        # Skip empty lines
        if not content:
            continue
        
        # Validation: optional '-' followed by one or more digits
        # No spaces allowed, no '+' allowed, no decimals
        valid_format = False
        if content.isdigit():
            valid_format = True
        elif content.startswith('-') and content[1:].isdigit():
            valid_format = True
            
        if not valid_format:
            print(f"ERR {i}")
            return

        try:
            val = int(content)
            # Range check
            if -1000000000 <= val <= 1000000000:
                numbers.append(val)
            else:
                print(f"ERR {i}")
                return
        except ValueError:
            print(f"ERR {i}")
            return

    if not numbers:
        print("EMPTY")
        return

    # Calculate Statistics
    total_sum = sum(numbers)
    min_val = min(numbers)
    max_val = max(numbers)
    
    # Median: sort and take element at (count - 1) // 2
    sorted_nums = sorted(numbers)
    count = len(sorted_nums)
    median = sorted_nums[(count - 1) // 2]
    
    # Mean as reduced fraction
    p = total_sum
    q = count
    common = gcd(p, q)
    p //= common
    q //= common
    
    # Ensure q is positive
    if q < 0:
        p = -p
        q = -q

    print(f"sum {total_sum}")
    print(f"min {min_val} max {max_val}")
    print(f"median {median}")
    print(f"mean {p}/{q}")

if __name__ == "__main__":
    solve()

