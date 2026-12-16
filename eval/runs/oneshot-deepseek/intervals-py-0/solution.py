import sys


def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return

    n = int(data[0])
    if n == 0:
        return

    intervals = []
    idx = 1
    for _ in range(n):
        a = int(data[idx])
        b = int(data[idx + 1])
        idx += 2
        intervals.append((a, b))

    intervals.sort()

    merged = []
    cur_start, cur_end = intervals[0]

    for a, b in intervals[1:]:
        # Overlap or adjacent (no integer strictly between cur_end and a)
        if a <= cur_end + 1:
            if b > cur_end:
                cur_end = b
        else:
            merged.append((cur_start, cur_end))
            cur_start, cur_end = a, b

    merged.append((cur_start, cur_end))

    out = []
    for a, b in merged:
        out.append(f"{a} {b}")
    sys.stdout.write("\n".join(out))


if __name__ == "__main__":
    main()
