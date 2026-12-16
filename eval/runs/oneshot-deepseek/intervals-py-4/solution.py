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
    cur_a, cur_b = intervals[0]

    for a, b in intervals[1:]:
        if a <= cur_b + 1:
            if b > cur_b:
                cur_b = b
        else:
            out.append((cur_a, cur_b))
            cur_a, cur_b = a, b

    out.append((cur_a, cur_b))

    sys.stdout.write("\n".join(f"{a} {b}" for a, b in out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
