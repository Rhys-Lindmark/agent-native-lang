import sys

def main():
    data = sys.stdin.read().split()
    if not data:
        return

    try:
        n = int(data[0])
    except ValueError:
        return

    intervals = []
    index = 1
    for i in range(n):
        if index + 1 >= len(data):
            break
        try:
            a = int(data[index])
            b = int(data[index + 1])
        except ValueError:
            break
        if a > b:
            a, b = b, a
        intervals.append((a, b))
        index += 2

    if not intervals:
        return

    intervals.sort(key=lambda x: x[0])

    merged = []
    current_start, current_end = intervals[0]

    for i in range(1, len(intervals)):
        next_start, next_end = intervals[i]
        if next_start <= current_end + 1:
            current_end = max(current_end, next_end)
        else:
            merged.append((current_start, current_end))
            current_start, current_end = next_start, next_end

    merged.append((current_start, current_end))

    for interval in merged:
        print(f"{interval[0]} {interval[1]}")

if __name__ == "__main__":
    main()
