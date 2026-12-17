import sys

def int_to_roman(n):
    if not (1 <= n <= 3999):
        return None
    vals = [
        (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
        (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
        (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
    ]
    out = []
    for v, s in vals:
        while n >= v:
            out.append(s)
            n -= v
    return "".join(out)

def roman_to_int(s):
    if not s or not s.isalpha() or s != s.upper():
        return None
    vals = {
        'I': 1, 'V': 5, 'X': 10, 'L': 50,
        'C': 100, 'D': 500, 'M': 1000,
    }
    for ch in s:
        if ch not in vals:
            return None
    total = 0
    i = 0
    L = len(s)
    # subtractive pairs
    pairs = {
        'IV': 4, 'IX': 9, 'XL': 40, 'XC': 90, 'CD': 400, 'CM': 900,
    }
    while i < L:
        if i + 1 < L and s[i:i+2] in pairs:
            total += pairs[s[i:i+2]]
            i += 2
        else:
            total += vals[s[i]]
            i += 1
    # verify canonical: re-encode and compare
    if int_to_roman(total) != s:
        return None
    return total

def is_valid_int_token(tok):
    if not tok or not tok.isdigit():
        return False
    if len(tok) > 1 and tok[0] == '0':
        return False
    return True

def main():
    out_lines = []
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        parts = line.split(' ')
        # tokens separated by single spaces; ensure no empty tokens
        if any(p == '' for p in parts):
            out_lines.append("ERR")
            continue
        cmd = parts[0]
        if cmd == "toroman":
            if len(parts) != 2:
                out_lines.append("ERR")
                continue
            tok = parts[1]
            if not is_valid_int_token(tok):
                out_lines.append("ERR")
                continue
            n = int(tok)
            r = int_to_roman(n)
            out_lines.append(r if r is not None else "ERR")
        elif cmd == "fromroman":
            if len(parts) != 2:
                out_lines.append("ERR")
                continue
            v = roman_to_int(parts[1])
            out_lines.append(str(v) if v is not None else "ERR")
        elif cmd == "add":
            if len(parts) != 3:
                out_lines.append("ERR")
                continue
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
