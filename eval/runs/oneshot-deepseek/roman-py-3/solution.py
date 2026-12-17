import sys

def int_to_roman(n: int) -> str:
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

ROMAN_VALUES = {
    'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000
}

def roman_to_int(s: str):
    if not s:
        return None
    # Validate canonical by converting int->roman and comparing.
    total = 0
    prev = 0
    for ch in s:
        if ch not in ROMAN_VALUES:
            return None
        v = ROMAN_VALUES[ch]
        total += v
        prev = v
    # The above naive sum only works with subtractive handling; redo properly:
    total = 0
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if ch not in ROMAN_VALUES:
            return None
        v = ROMAN_VALUES[ch]
        if i + 1 < n and ROMAN_VALUES[s[i+1]] > v:
            # subtractive pair
            pair = s[i:i+2]
            if pair not in ("IV", "IX", "XL", "XC", "CD", "CM"):
                return None
            total += ROMAN_VALUES[s[i+1]] - v
            i += 2
        else:
            total += v
            i += 1
    if total < 1 or total > 3999:
        return None
    if int_to_roman(total) != s:
        return None
    return total

def is_valid_decimal(nstr: str) -> bool:
    if not nstr:
        return False
    if not nstr.isdigit():
        return False
    if len(nstr) > 1 and nstr[0] == '0':
        return False
    return True

def main():
    out_lines = []
    for line in sys.stdin:
        # Each non-blank input line is one query
        stripped = line.rstrip('\n')
        if stripped.strip() == '':
            continue
        tokens = stripped.split(' ')
        # tokens separated by single spaces => no empty tokens expected, but be safe
        if any(t == '' for t in tokens):
            out_lines.append("ERR")
            continue
        cmd = tokens[0]
        if cmd == "toroman":
            if len(tokens) != 2:
                out_lines.append("ERR")
                continue
            nstr = tokens[1]
            if not is_valid_decimal(nstr):
                out_lines.append("ERR")
                continue
            n = int(nstr)
            if n < 1 or n > 3999:
                out_lines.append("ERR")
                continue
            out_lines.append(int_to_roman(n))
        elif cmd == "fromroman":
            if len(tokens) != 2:
                out_lines.append("ERR")
                continue
            val = roman_to_int(tokens[1])
            if val is None:
                out_lines.append("ERR")
                continue
            out_lines.append(str(val))
        elif cmd == "add":
            if len(tokens) != 3:
                out_lines.append("ERR")
                continue
            v1 = roman_to_int(tokens[1])
            v2 = roman_to_int(tokens[2])
            if v1 is None or v2 is None:
                out_lines.append("ERR")
                continue
            total = v1 + v2
            if total < 1 or total > 3999:
                out_lines.append("ERR")
                continue
            out_lines.append(int_to_roman(total))
        else:
            out_lines.append("ERR")
    sys.stdout.write("\n".join(out_lines) + ("\n" if out_lines else ""))

if __name__ == "__main__":
    main()
