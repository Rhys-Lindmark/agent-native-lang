import sys

VALUES = [
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
]

ROMAN_TO_VALUE = {sym: val for val, sym in VALUES}


def to_roman(n):
    if not isinstance(n, int) or not (1 <= n <= 3999):
        return None
    parts = []
    for val, sym in VALUES:
        while n >= val:
            parts.append(sym)
            n -= val
    return "".join(parts)


def from_roman(s):
    if not isinstance(s, str) or not s:
        return None
    if not all('A' <= c <= 'Z' for c in s):
        return None
    total = 0
    i = 0
    L = len(s)
    while i < L:
        if i + 1 < L and s[i:i+2] in ROMAN_TO_VALUE:
            total += ROMAN_TO_VALUE[s[i:i+2]]
            i += 2
        elif s[i] in ROMAN_TO_VALUE:
            total += ROMAN_TO_VALUE[s[i]]
            i += 1
        else:
            return None
    if not (1 <= total <= 3999):
        return None
    if to_roman(total) != s:
        return None
    return total


def is_valid_decimal(nstr):
    if not nstr:
        return False
    if not all('0' <= c <= '9' for c in nstr):
        return False
    if len(nstr) > 1 and nstr[0] == '0':
        return False
    return True


def process_line(line):
    tokens = line.split(' ')
    if any(t == '' for t in tokens):
        return "ERR"
    cmd = tokens[0]
    if cmd == "toroman":
        if len(tokens) != 2:
            return "ERR"
        nstr = tokens[1]
        if not is_valid_decimal(nstr):
            return "ERR"
        n = int(nstr)
        if not (1 <= n <= 3999):
            return "ERR"
        return to_roman(n)
    elif cmd == "fromroman":
        if len(tokens) != 2:
            return "ERR"
        v = from_roman(tokens[1])
        if v is None:
            return "ERR"
        return str(v)
    elif cmd == "add":
        if len(tokens) != 3:
            return "ERR"
        a = from_roman(tokens[1])
        b = from_roman(tokens[2])
        if a is None or b is None:
            return "ERR"
        total = a + b
        if not (1 <= total <= 3999):
            return "ERR"
        return to_roman(total)
    else:
        return "ERR"


def selftest():
    # basic conversions
    assert to_roman(1) == "I"
    assert to_roman(4) == "IV"
    assert to_roman(9) == "IX"
    assert to_roman(40) == "XL"
    assert to_roman(90) == "XC"
    assert to_roman(400) == "CD"
    assert to_roman(900) == "CM"
    assert to_roman(1994) == "MCMXCIV"
    assert to_roman(3999) == "MMMCMXCIX"
    assert to_roman(0) is None
    assert to_roman(4000) is None
    assert to_roman(-5) is None

    # from_roman valid
    assert from_roman("I") == 1
    assert from_roman("IV") == 4
    assert from_roman("MCMXCIV") == 1994
    assert from_roman("MMMCMXCIX") == 3999

    # from_roman invalid (non-canonical or malformed)
    assert from_roman("IIII") is None
    assert from_roman("IC") is None
    assert from_roman("VX") is None
    assert from_roman("MMMM") is None
    assert from_roman("xiv") is None
    assert from_roman("") is None
    assert from_roman("ABC") is None
    assert from_roman("XIIX") is None
    assert from_roman("IIV") is None

    # decimal validation
    assert is_valid_decimal("1") is True
    assert is_valid_decimal("1994") is True
    assert is_valid_decimal("0") is True
    assert is_valid_decimal("01") is False
    assert is_valid_decimal("") is False
    assert is_valid_decimal("-1") is False
    assert is_valid_decimal("+1") is False
    assert is_valid_decimal("1a") is False

    # process_line examples
    assert process_line("toroman 1994") == "MCMXCIV"
    assert process_line("fromroman XIV") == "14"
    assert process_line("fromroman IIII") == "ERR"
    assert process_line("add X V") == "XV"

    # process_line edge cases
    assert process_line("toroman 0") == "ERR"
    assert process_line("toroman 4000") == "ERR"
    assert process_line("toroman 01") == "ERR"
    assert process_line("toroman -1") == "ERR"
    assert process_line("toroman") == "ERR"
    assert process_line("toroman 1 2") == "ERR"
    assert process_line("fromroman mcmxciv") == "ERR"
    assert process_line("fromroman") == "ERR"
    assert process_line("add X") == "ERR"
    assert process_line("add X Y") == "ERR"
    assert process_line("add MMMM I") == "ERR"
    assert process_line("add MMMCMXCIX I") == "ERR"  # 3999+1 overflow
    assert process_line("bogus 1") == "ERR"
    assert process_line("") == "ERR"
    assert process_line("toroman  1") == "ERR"  # double space -> empty token


def main():
    out_lines = []
    for line in sys.stdin:
        line = line.rstrip('\n').rstrip('\r')
        if line == "":
            continue
        out_lines.append(process_line(line))
    sys.stdout.write("\n".join(out_lines))
    if out_lines:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
