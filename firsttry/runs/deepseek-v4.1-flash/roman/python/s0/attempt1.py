import sys

VALUES = [
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
]

def to_roman(n):
    if not (1 <= n <= 3999):
        return None
    out = []
    for v, s in VALUES:
        while n >= v:
            out.append(s)
            n -= v
    return "".join(out)

def from_roman(s):
    if not s or not s.isupper():
        return None
    i = 0
    total = 0
    for v, sym in VALUES:
        while s.startswith(sym, i):
            total += v
            i += len(sym)
    if i != len(s):
        return None
    # canonical check
    if to_roman(total) != s:
        return None
    return total

def is_valid_int_token(t):
    if not t or not t.isdigit():
        return False
    if len(t) > 1 and t[0] == '0':
        return False
    return True

def main():
    out_lines = []
    for line in sys.stdin:
        line = line.rstrip("\n")
        if line.strip() == "":
            continue
        parts = line.split(" ")
        # tokens separated by single spaces means no empty tokens
        if any(p == "" for p in parts):
            out_lines.append("ERR")
            continue
        cmd = parts[0]
        if cmd == "toroman":
            if len(parts) != 2 or not is_valid_int_token(parts[1]):
                out_lines.append("ERR")
                continue
            n = int(parts[1])
            r = to_roman(n)
            out_lines.append(r if r is not None else "ERR")
        elif cmd == "fromroman":
            if len(parts) != 2:
                out_lines.append("ERR")
                continue
            v = from_roman(parts[1])
            out_lines.append(str(v) if v is not None else "ERR")
        elif cmd == "add":
            if len(parts) != 3:
                out_lines.append("ERR")
                continue
            a = from_roman(parts[1])
            b = from_roman(parts[2])
            if a is None or b is None:
                out_lines.append("ERR")
                continue
            total = a + b
            r = to_roman(total)
            out_lines.append(r if r is not None else "ERR")
        else:
            out_lines.append("ERR")
    sys.stdout.write("\n".join(out_lines))
    if out_lines:
        sys.stdout.write("\n")

if __name__ == "__main__":
    main()
