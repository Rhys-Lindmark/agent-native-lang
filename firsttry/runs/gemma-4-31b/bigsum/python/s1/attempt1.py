import sys

def solve():
    """
    Reads integers from stdin, calculates the total sum and the maximum prefix sum.
    Python 3 handles arbitrarily large integers automatically, satisfying the 
    requirement for exact sums beyond 64 bits.
    """
    total_sum = 0
    max_prefix_sum = 0
    current_prefix_sum = 0
    
    # Read from stdin line by line
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        
        try:
            # Convert line to integer
            val = int(line)
            
            # Update running total
            current_prefix_sum += val
            
            # Update the maximum prefix sum encountered so far
            if current_prefix_sum > max_prefix_sum:
                max_prefix_sum = current_prefix_sum
                
        except ValueError:
            # In case of non-integer input, the problem implies standard integer input,
            # but we handle it gracefully.
            continue

    # The total sum is the final value of the running prefix sum
    total_sum = current_prefix_sum
    
    # Output results: 
    # 1. The exact sum of all integers
    # 2. The maximum prefix sum (initialized to 0 to account for empty prefix)
    sys.stdout.write(f"{total_sum}\n{max_prefix_sum}\n")

if __name__ == "__main__":
    solve()
