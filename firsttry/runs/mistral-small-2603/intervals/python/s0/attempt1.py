import sys

def merge_intervals(intervals):
    if not intervals:
        return []

    # Sort intervals based on the start value
    intervals.sort(key=lambda x: x[0])

    merged = [intervals[0]]
    for current in intervals[1:]:
        last = merged[-1]
        if current[0] <= last[1] + 1:
            # Can merge: either overlap or are adjacent
            new_start = last[0]
            new_end = max(last[1], current[1])
            merged[-1] = (new_start, new_end)
        else:
            merged.append(current)

    return merged

def main():
    data = sys.stdin.read().split()
    if not data:
        return

    try:
        n = int(data[0])
    except ValueError:
        print("ERR", file=sys.stderr)
        return

    intervals = []
    index = 1
    for i in range(n):
        if index + 1 >= len(data):
            print("ERR", file=sys.stderr)
            return
        try:
            a = int(data[index])
            b = int(data[index + 1])
        except ValueError:
            print("ERR", file=sys.stderr)
            return
        if a > b:
            print("ERR", file=sys.stderr)
            return
        intervals.append((a, b))
        index += 2

    merged = merge_intervals(intervals)
    for interval in merged:
        print(f"{interval[0]} {interval[1]}")

if __name__ == "__main__":
    main()
