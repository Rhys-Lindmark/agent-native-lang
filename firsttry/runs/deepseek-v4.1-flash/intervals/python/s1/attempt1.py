import sys

def main():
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
    try:
        for _ in range(n):
            a = int(data[idx]); b = int(data[idx + 1])
            idx += 2
            if a > b:
                print("ERR")
                return
            intervals.append((a, b))
    except Exception:
        print("ERR")
        return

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

    out = []
    for a, b in merged:
        out.append(f"{a} {b}")
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("ERR")
    sys.exit(0)
