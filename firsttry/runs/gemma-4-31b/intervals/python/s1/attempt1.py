import sys

def solve():
    # Read all input at once for performance
    input_data = sys.stdin.read().split()
    if not input_data:
        return
    
    try:
        n = int(input_data[0])
    except (ValueError, IndexError):
        return

    if n == 0:
        return

    # Extract intervals from the input list
    intervals = []
    idx = 1
    for _ in range(n):
        if idx + 1 < len(input_data):
            a = int(input_data[idx])
            b = int(input_data[idx+1])
            intervals.append((a, b))
            idx += 2
        else:
            break

    # Sort intervals by start point to process them linearly
    intervals.sort()

    if not intervals:
        return

    # Merge process
    merged = []
    curr_start, curr_end = intervals[0]

    for i in range(1, len(intervals)):
        next_start, next_end = intervals[i]
        
        # Rule: Merge if they overlap OR are adjacent on integers.
        # [1, 2] and [3, 4] merge if next_start <= curr_end + 1.
        if next_start <= curr_end + 1:
            # Update end to the maximum of the two to handle nested intervals
            if next_end > curr_end:
                curr_end = next_end
        else:
            # No overlap or adjacency, push the finished interval and start a new one
            merged.append((curr_start, curr_end))
            curr_start, curr_end = next_start, next_end

    # Append the final interval
    merged.append((curr_start, curr_end))

    # Print the merged intervals
    output = []
    for start, end in merged:
        output.append(f"{start} {end}")
    
    sys.stdout.write("\n".join(output) + "\n")

if __name__ == "__main__":
    solve()
