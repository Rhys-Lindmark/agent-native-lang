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
    for value, sym in VALUES:
        while n >= value:
            out.append(sym)
            n -= value
    return "".join(out)


def from_roman(s):
    # Only canonical numerals are accepted: parse, then require that the
    # value's canonical form is exactly the input (rejects IIII, IC, VX,
    # MMMM, lowercase, empty, and anything else non-canonical).
    if not s:
        return None
    table = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    total = 0
    for i, ch in enumerate(s):
        if ch not in table:
            return None
        v = table[ch]
        nxt = table.get(s[i + 1]) if i + 1 < len(s) else 0
        if nxt > v:
            total -= v
        else:
            total += v
    if not (1 <= total <= 3999):
        return None
    if to_roman(total) != s:
        return None
    return total


def is_decimal(tok):
    return tok.isdigit() and tok.isascii() and (tok == "0" or tok[0] != "0")


def handle(line):
    parts = line.split(" ")
    if not parts:
        return "ERR"
    cmd = parts[0]
    if cmd == "toroman" and len(parts) == 2:
        tok = parts[1]
        if not is_decimal(tok):
            return "ERR"
        r = to_roman(int(tok))
        return r if r is not None else "ERR"
    if cmd == "fromroman" and len(parts) == 2:
        v = from_roman(parts[1])
        return str(v) if v is not None else "ERR"
    if cmd == "add" and len(parts) == 3:
        a = from_roman(parts[1])
        b = from_roman(parts[2])
        if a is None or b is None:
            return "ERR"
        r = to_roman(a + b)
        return r if r is not None else "ERR"
    return "ERR"


def main():
    out = []
    for raw in sys.stdin.read().split("\n"):
        line = raw.rstrip("\r")
        if line.strip() == "":
            continue
        out.append(handle(line))
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
