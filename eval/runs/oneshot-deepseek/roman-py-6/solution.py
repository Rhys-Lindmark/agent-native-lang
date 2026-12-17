import sys

def int_to_roman(n):
    if not (1 <= n <= 3999):
        return None
    vals = [
        (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
        (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
        (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")
    ]
    out = []
    for v, s in vals:
        while n >= v:
            out.append(s)
            n -= v
    return "".join(out)

def roman_to_int(s):
    if not s:
        return None
    vals = {
        'I': 1, 'V': 5, 'X': 10, 'L': 50,
        'C': 100, 'D': 500, 'M': 1000
    }
    # Validate characters
    for ch in s:
        if ch not in vals:
            return None
    # Validate canonical form: convert and check round trip
    total = 0
    i = 0
    n = len(s)
    # Standard parse with subtractive
    prev = 0
    total = 0
    for ch in reversed(s):
        v = vals[ch]
        if v < prev:
            total -= v
        else:
            total += v
            prev = v
    if total < 1 or total > 3999:
        return None
    if int_to_roman(total) != s:
        return None
    return total

def is_valid_uint(s):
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
        # Tokens separated by single spaces; reject empty tokens from double spaces
        if any(t == "" for t in tokens):
            out_lines.append("ERR")
            continue
        cmd = tokens[0]
        if cmd == "toroman":
            if len(tokens) != 2:
                out_lines.append("ERR")
                continue
            arg = tokens[1]
            if not is_valid_uint(arg):
                out_lines.append("ERR")
                continue
            n = int(arg)
            r = int_to_roman(n)
            out_lines.append(r if r is not None else "ERR")
        elif cmd == "fromroman":
            if len(tokens) != 2:
                out_lines.append("ERR")
                continue
            v = roman_to_int(tokens[1])
            out_lines.append(str(v) if v is not None else "ERR")
        elif cmd == "add":
            if len(tokens) != 3:
                out_lines.append("ERR")
                continue
            a = roman_to_int(tokens[1])
            b = roman_to_int(tokens[2])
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
