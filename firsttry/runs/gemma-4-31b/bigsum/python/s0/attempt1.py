import sys

def solve():
    """
    Reads integers from stdin, calculates the total sum and the 
    maximum prefix sum (including the empty prefix).
    """
    total_sum = 0
    max_prefix_sum = 0
    current_prefix_sum = 0
    
    # Read all lines from standard input
    try:
        # sys.stdin is an iterator that yields lines
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            
            try:
                # Python 3 integers handle arbitrary precision, 
                # so 10^18 and total sums exceeding 64-bit are handled automatically.
                val = int(line)
                current_prefix_sum += val
                
                # Update total sum
                total_sum += val
                
                # Update max prefix sum (empty prefix is 0, so max_prefix_sum starts at 0)
                if current_prefix_sum > max_prefix_sum:
                    max_prefix_sum = current_prefix_sum
            except ValueError:
                # If a line is not a valid integer, the prompt implies we ignore 
                # blank lines; usually, non-integers in this context are ignored 
                # or handled as errors. Given the constraints, we skip.
                continue
                
    except EOFError:
        pass

    # Print the exact total sum and the maximum prefix sum
    sys.stdout.write(str(total_sum) + '\n')
    sys.stdout.write(str(max_prefix_sum) + '\n')

if __name__ == "__main__":
    solve()
