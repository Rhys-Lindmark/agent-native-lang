import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    if not data:
        return

    try:
        n = int(data[0])
    except Exception:
        print("ERR")
        return

    if n < 0 or n > 100000:
        print("ERR")
        return

    if len(data) < 1 + 2 * n:
        print("ERR")
        return

    intervals = []
    idx = 1
    for _ in range(n):
        try:
            a = int(data[idx])
            b = int(data[idx + 1])
        except Exception:
            print("ERR")
            return
        idx += 2
        if a > b:
            print("ERR")
            return
        intervals.append((a, b))

    if n == 0:
        return

    intervals.sort()

    merged = []
    cur_a, cur_b = intervals[0]

    for a, b in intervals[1:]:
        if a <= cur_b + 1:
            if b > cur_b:
                cur_b = b
        else:
            merged.append((cur_a, cur_b))
            cur_a, cur_b = a, b

    merged.append((cur_a, cur_b))

    out = "\n".join(f"{a} {b}" for a, b in merged)
    sys.stdout.write(out + "\n")


if __name__ == "__main__":
    main()
