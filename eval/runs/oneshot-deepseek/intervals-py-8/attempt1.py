import sys


def main() -> None:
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

    out = []
    cur_start, cur_end = intervals[0]

    for a, b in intervals[1:]:
        if a <= cur_end + 1:
            if b > cur_end:
                cur_end = b
        else:
            out.append(f"{cur_start} {cur_end}")
            cur_start, cur_end = a, b

    out.append(f"{cur_start} {cur_end}")
    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
