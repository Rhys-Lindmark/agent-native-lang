import sys
import math


def main():
    data = sys.stdin.buffer.read().decode('utf-8', errors='replace')
    # Split into lines, keeping track of line numbers. Handle trailing newline.
    if data == '':
        lines = []
    else:
        lines = data.split('\n')
        # If data ends with newline, split produces a trailing empty string
        # which represents no line. Remove it.
        if lines and lines[-1] == '':
            lines.pop()

    values = []
    for idx, line in enumerate(lines, start=1):
        if line == '':
            continue
        # Validate: optional '-' followed by one or more digits
        s = line
        if s.startswith('-'):
            digits = s[1:]
        else:
            digits = s
        if len(digits) == 0 or not digits.isdigit():
            print(f"ERR {idx}")
            return
        # Note: isdigit() accepts some unicode digits; we need ASCII 0-9 only.
        # Check explicitly.
        if not all('0' <= c <= '9' for c in digits):
            print(f"ERR {idx}")
            return
        v = int(s)
        if v < -1000000000 or v > 1000000000:
            print(f"ERR {idx}")
            return
        values.append(v)

    if not values:
        print("EMPTY")
        return

    total = sum(values)
    mn = min(values)
    mx = max(values)
    sv = sorted(values)
    n = len(sv)
    median = sv[(n - 1) // 2]
    # mean = total / n, reduced
    g = math.gcd(abs(total), n)
    p = total // g
    q = n // g
    if q < 0:
        p = -p
        q = -q

    print(f"sum {total}")
    print(f"min {mn} max {mx}")
    print(f"median {median}")
    print(f"mean {p}/{q}")


if __name__ == '__main__':
    main()
    sys.exit(0)
