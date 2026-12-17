import sys

def to_roman(n):
    if not (1 <= n <= 3999):
        return None
    vals = [
        (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
        (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
        (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")
    ]
    res = []
    for v, s in vals:
        while n >= v:
            res.append(s)
            n -= v
    return "".join(res)

def from_roman(s):
    if not s or not s.isupper():
        return None
    vals = {
        'I': 1, 'V': 5, 'X': 10, 'L': 50,
        'C': 100, 'D': 500, 'M': 1000
    }
    total = 0
    prev = 0
    for ch in reversed(s):
        if ch not in vals:
            return None
        v = vals[ch]
        if v < prev:
            total -= v
        else:
            total += v
            prev = v
    if not (1 <= total <= 3999):
        return None
    # canonical check
    if to_roman(total) != s:
        return None
    return total

def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip("\n")
        if line.strip() == "":
            continue
        tokens = line.split(" ")
        # tokens separated by single spaces; reject empty tokens from multiple spaces
        if any(t == "" for t in tokens):
            out.append("ERR")
            continue
        cmd = tokens[0]
        if cmd == "toroman":
            if len(tokens) != 2:
                out.append("ERR")
                continue
            arg = tokens[1]
            if not arg.isdigit():
                out.append("ERR")
                continue
            # no leading zero (except "0" which is invalid anyway)
            if len(arg) > 1 and arg[0] == '0':
                out.append("ERR")
                continue
            n = int(arg)
            r = to_roman(n)
            out.append(r if r is not None else "ERR")
        elif cmd == "fromroman":
            if len(tokens) != 2:
                out.append("ERR")
                continue
            v = from_roman(tokens[1])
            out.append(str(v) if v is not None else "ERR")
        elif cmd == "add":
            if len(tokens) != 3:
                out.append("ERR")
                continue
            a = from_roman(tokens[1])
            b = from_roman(tokens[2])
            if a is None or b is None:
                out.append("ERR")
                continue
            s = a + b
            r = to_roman(s)
            out.append(r if r is not None else "ERR")
        else:
            out.append("ERR")
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")

if __name__ == "__main__":
    main()
    sys.exit(0)
