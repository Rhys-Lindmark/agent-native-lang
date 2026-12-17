import sys

VALUES = [
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
]

def int_to_roman(n):
    if not (1 <= n <= 3999):
        return None
    out = []
    for v, s in VALUES:
        while n >= v:
            out.append(s)
            n -= v
    return "".join(out)

def roman_to_int(s):
    if not s or not s.isascii() or not s.isupper():
        return None
    i = 0
    total = 0
    for v, sym in VALUES:
        while s.startswith(sym, i):
            total += v
            i += len(sym)
    if i != len(s):
        return None
    if not (1 <= total <= 3999):
        return None
    if int_to_roman(total) != s:
        return None
    return total

def is_valid_decimal(tok):
    if not tok or not tok.isascii() or not tok.isdigit():
        return False
    if tok[0] == '0':
        return False
    return True

def main():
    out_lines = []
    for line in sys.stdin:
        line = line.rstrip("\n")
        if line.strip() == "":
            continue
        parts = line.split(" ")
        # Reject if tokens aren't separated by exactly single spaces (no empty tokens)
        if any(p == "" for p in parts):
            out_lines.append("ERR")
            continue
        cmd = parts[0]
        if cmd == "toroman" and len(parts) == 2:
            tok = parts[1]
            if not is_valid_decimal(tok):
                out_lines.append("ERR")
                continue
            n = int(tok)
            r = int_to_roman(n)
            out_lines.append(r if r is not None else "ERR")
        elif cmd == "fromroman" and len(parts) == 2:
            v = roman_to_int(parts[1])
            out_lines.append(str(v) if v is not None else "ERR")
        elif cmd == "add" and len(parts) == 3:
            a = roman_to_int(parts[1])
            b = roman_to_int(parts[2])
            if a is None or b is None:
                out_lines.append("ERR")
                continue
            total = a + b
            r = int_to_roman(total)
            out_lines.append(r if r is not None else "ERR")
        else:
            out_lines.append("ERR")
    sys.stdout.write("\n".join(out_lines))
    if out_lines:
        sys.stdout.write("\n")

if __name__ == "__main__":
    main()
