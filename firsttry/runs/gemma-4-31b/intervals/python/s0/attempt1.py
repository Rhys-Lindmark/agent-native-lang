import sys

def solve():
    # Read all input from stdin
    input_data = sys.stdin.read().split()
    if not input_data:
        return

    try:
        # The first element is the number of intervals
        n = int(input_data[0])
    except (ValueError, IndexError):
        return

    if n == 0:
        return

    # Parse intervals from the remaining input
    intervals = []
    idx = 1
    for _ in range(n):
        if idx + 1 < len(input_data):
            try:
                a = int(input_data[idx])
                b = int(input_data[idx+1])
                intervals.append((a, b))
                idx += 2
            except ValueError:
                # In case of malformed integers, we stop or skip
                break
        else:
            break

    if not intervals:
        return

    # Sort intervals by start point to allow linear merging
    intervals.sort()

    merged = []
    if intervals:
        curr_start, curr_end = intervals[0]

        for i in range(1, len(intervals)):
            next_start, next_end = intervals[i]
            
            # The problem states intervals merge if they overlap OR are adjacent.
            # [1, 2] and [3, 4] merge into [1, 4].
            # This means if next_start <= curr_end + 1, they merge.
            if next_start <= curr_end + 1:
                curr_end = max(curr_end, next_end)
            else:
                merged.append((curr_start, curr_end))
                curr_start, curr_end = next_start, next_end
        
        # Append the final interval
        merged.append((curr_start, curr_end))

    # Print the resulting merged intervals
    for start, end in merged:
        sys.stdout.write(f"{start} {end}\n")

if __name__ == "__main__":
    solve()

