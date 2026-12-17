import sys

ROMAN_VALUES = [
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
]


def to_roman(n):
    if not (1 <= n <= 3999):
        return None
    out = []
    for value, sym in ROMAN_VALUES:
        while n >= value:
            out.append(sym)
            n -= value
    return "".join(out)


def from_roman(s):
    if not s:
        return None
    result = 0
    i = 0
    n = len(s)
    for value, sym in ROMAN_VALUES:
        while i < n and s.startswith(sym, i):
            result += value
            i += len(sym)
    if i != n:
        return None
    if not (1 <= result <= 3999):
        return None
    if to_roman(result) != s:
        return None
    return result


def is_valid_number(s):
    if not s:
        return False
    if not s.isdigit():
        return False
    if len(s) > 1 and s[0] == '0':
        return False
    return True


def main():
    out_lines = []
    for line in sys.stdin:
        line = line.rstrip("\n")
        if line.strip() == "":
            continue
        tokens = line.split(" ")
        if any(t == "" for t in tokens):
            out_lines.append("ERR")
            continue
        cmd = tokens[0]
        if cmd == "toroman" and len(tokens) == 2:
            arg = tokens[1]
            if not is_valid_number(arg):
                out_lines.append("ERR")
                continue
            n = int(arg)
            r = to_roman(n)
            out_lines.append(r if r is not None else "ERR")
        elif cmd == "fromroman" and len(tokens) == 2:
            v = from_roman(tokens[1])
            out_lines.append(str(v) if v is not None else "ERR")
        elif cmd == "add" and len(tokens) == 3:
            a = from_roman(tokens[1])
            b = from_roman(tokens[2])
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
