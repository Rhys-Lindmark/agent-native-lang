import sys

ROMAN_VALUES = [
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
]

ROMAN_MAP = {sym: val for val, sym in ROMAN_VALUES}


def int_to_roman(n):
    if not isinstance(n, int) or n < 1 or n > 3999:
        return None
    parts = []
    for val, sym in ROMAN_VALUES:
        while n >= val:
            parts.append(sym)
            n -= val
    return "".join(parts)


def roman_to_int(s):
    if not isinstance(s, str) or not s:
        return None
    if s != int_to_roman(roman_to_int_raw(s) or 0):
        return None
    return roman_to_int_raw(s)


def roman_to_int_raw(s):
    total = 0
    i = 0
    n = len(s)
    while i < n:
        # try two-char subtractive
        if i + 1 < n and s[i:i+2] in ROMAN_MAP:
            total += ROMAN_MAP[s[i:i+2]]
            i += 2
        elif s[i] in ROMAN_MAP:
            total += ROMAN_MAP[s[i]]
            i += 1
        else:
            return None
    return total


def parse_decimal(tok):
    if not tok or not tok.isdigit():
        return None
    if len(tok) > 1 and tok[0] == "0":
        return None
    if tok != str(int(tok)):
        return None
    return int(tok)


def parse_roman(tok):
    if not tok:
        return None
    val = roman_to_int_raw(tok)
    if val is None:
        return None
    if int_to_roman(val) != tok:
        return None
    return val


def process_line(line):
    tokens = line.split(" ")
    if not tokens or tokens == [""]:
        return None
    cmd = tokens[0]
    if cmd == "toroman":
        if len(tokens) != 2:
            return "ERR"
        n = parse_decimal(tokens[1])
        if n is None or n < 1 or n > 3999:
            return "ERR"
        return int_to_roman(n)
    elif cmd == "fromroman":
        if len(tokens) != 2:
            return "ERR"
        v = parse_roman(tokens[1])
        if v is None:
            return "ERR"
        return str(v)
    elif cmd == "add":
        if len(tokens) != 3:
            return "ERR"
        a = parse_roman(tokens[1])
        b = parse_roman(tokens[2])
        if a is None or b is None:
            return "ERR"
        total = a + b
        if total < 1 or total > 3999:
            return "ERR"
        return int_to_roman(total)
    else:
        return "ERR"


def selftest():
    # toroman basics
    assert int_to_roman(1) == "I"
    assert int_to_roman(4) == "IV"
    assert int_to_roman(9) == "IX"
    assert int_to_roman(40) == "XL"
    assert int_to_roman(90) == "XC"
    assert int_to_roman(400) == "CD"
    assert int_to_roman(900) == "CM"
    assert int_to_roman(1994) == "MCMXCIV"
    assert int_to_roman(3999) == "MMMCMXCIX"
    assert int_to_roman(0) is None
    assert int_to_roman(4000) is None

    # fromroman basics
    assert roman_to_int("XIV") == 14
    assert roman_to_int("MCMXCIV") == 1994
    assert roman_to_int("I") == 1
    assert roman_to_int("MMMCMXCIX") == 3999

    # invalid numerals
    assert roman_to_int("IIII") is None
    assert roman_to_int("IC") is None
    assert roman_to_int("VX") is None
    assert roman_to_int("MMMM") is None
    assert roman_to_int("xiv") is None
    assert roman_to_int("") is None

    # parse decimal
    assert parse_decimal("1994") == 1994
    assert parse_decimal("0") == 0
    assert parse_decimal("01") is None
    assert parse_decimal("-1") is None
    assert parse_decimal("+1") is None
    assert parse_decimal("abc") is None
    assert parse_decimal("") is None

    # process_line examples
    assert process_line("toroman 1994") == "MCMXCIV"
    assert process_line("fromroman XIV") == "14"
    assert process_line("fromroman IIII") == "ERR"
    assert process_line("add X V") == "XV"

    # add edge: overflow
    assert process_line("add MMM MMM") == "ERR"
    assert process_line("add MMMCMXCIX I") == "ERR"

    # add edge: underflow impossible since inputs >=1, but combined min
    assert process_line("add I I") == "II"

    # wrong token counts
    assert process_line("toroman") == "ERR"
    assert process_line("toroman 1 2") == "ERR"
    assert process_line("fromroman") == "ERR"
    assert process_line("add X") == "ERR"
    assert process_line("add X V I") == "ERR"

    # unknown command
    assert process_line("foo 1") == "ERR"
    assert process_line("") == "ERR"

    # toroman range
    assert process_line("toroman 0") == "ERR"
    assert process_line("toroman 4000") == "ERR"
    assert process_line("toroman 01") == "ERR"
    assert process_line("toroman -5") == "ERR"

    # fromroman noncanonical
    assert process_line("fromroman xiv") == "ERR"
    assert process_line("fromroman MMMM") == "ERR"


def main():
    out_lines = []
    for line in sys.stdin:
        line = line.rstrip("\n")
        if line.strip() == "":
            continue
        res = process_line(line)
        if res is not None:
            out_lines.append(res)
    sys.stdout.write("\n".join(out_lines))
    if out_lines:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
