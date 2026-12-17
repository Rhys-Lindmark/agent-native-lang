import sys

ROMAN_VALUES = [
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
]

def to_roman(n):
    if not (1 <= n <= 3999):
        return None
    result = []
    for value, sym in ROMAN_VALUES:
        while n >= value:
            result.append(sym)
            n -= value
    return "".join(result)

def from_roman(s):
    if not s or any(c not in "IVXLCDM" for c in s):
        return None
    i = 0
    total = 0
    for value, sym in ROMAN_VALUES:
        while s.startswith(sym, i):
            total += value
            i += len(sym)
        if i == len(s):
            break
    if i != len(s):
        return None
    if to_roman(total) != s:
        return None
    return total

def is_valid_int(s):
    return s.isdigit() and (s == "0" or s[0] != "0")

def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip("\n")
        if line.strip() == "":
            continue
        parts = line.split(" ")
        if any(p == "" for p in parts):
            out.append("ERR")
            continue
        cmd = parts[0]
        if cmd == "toroman" and len(parts) == 2:
            arg = parts[1]
            if not is_valid_int(arg):
                out.append("ERR")
                continue
            n = int(arg)
            r = to_roman(n)
            out.append(r if r is not None else "ERR")
        elif cmd == "fromroman" and len(parts) == 2:
            v = from_roman(parts[1])
            out.append(str(v) if v is not None else "ERR")
        elif cmd == "add" and len(parts) == 3:
            a = from_roman(parts[1])
            b = from_roman(parts[2])
            if a is None or b is None:
                out.append("ERR")
            else:
                r = to_roman(a + b)
                out.append(r if r is not None else "ERR")
        else:
            out.append("ERR")
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))

if __name__ == "__main__":
    main()
