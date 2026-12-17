import sys
import math

def main():
    data = sys.stdin.buffer.read()
    # Split preserving line structure; handle possible trailing newline
    lines = data.split(b'\n')
    if lines and lines[-1] == b'':
        # Trailing newline produced an empty last element; remove it
        # unless the entire input was empty (then lines == [b''])
        lines = lines[:-1]
    # If input was completely empty (zero bytes), lines == [b''] -> treat as no lines
    if data == b'':
        lines = []

    values = []
    for idx, line in enumerate(lines, start=1):
        if line == b'':
            continue
        # Validate: optional '-' followed by one or more digits
        s = line
        body = s
        neg = False
        if body[:1] == b'-':
            neg = True
            body = body[1:]
        if len(body) == 0 or not body.isdigit():
            print(f"ERR {idx}")
            return
        # All characters are ASCII digits (isdigit on bytes checks 0-9)
        # Convert to int
        val = int(body)
        if neg:
            val = -val
        if val < -1000000000 or val > 1000000000:
            print(f"ERR {idx}")
            return
        values.append(val)

    if not values:
        print("EMPTY")
        return

    total = sum(values)
    mn = min(values)
    mx = max(values)
    sv = sorted(values)
    n = len(sv)
    median = sv[(n - 1) // 2]

    # mean as reduced fraction
    p = total
    q = n
    g = math.gcd(abs(p), q)
    p //= g
    q //= g
    if q < 0:
        q = -q
        p = -p

    print(f"sum {total}")
    print(f"min {mn} max {mx}")
    print(f"median {median}")
    print(f"mean {p}/{q}")

if __name__ == "__main__":
    main()
