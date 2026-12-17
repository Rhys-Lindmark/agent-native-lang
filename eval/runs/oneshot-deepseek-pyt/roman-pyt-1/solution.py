import sys

ROMAN_VALUES = [
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
]

def int_to_roman(n):
    if not (1 <= n <= 3999):
        return None
    out = []
    for val, sym in ROMAN_VALUES:
        while n >= val:
            out.append(sym)
            n -= val
    return "".join(out)

def roman_to_int(s):
    if not s:
        return None
    # Must be uppercase canonical numeral
    i = 0
    total = 0
    n = len(s)
    # Build value by greedy matching against canonical table
    idx = 0
    table = ROMAN_VALUES
    pos = 0
    while pos < n:
        matched = False
        for val, sym in table:
            if s.startswith(sym, pos):
                total += val
                pos += len(sym)
                matched = True
                break
        if not matched:
            return None
    # Verify canonical: converting back must equal input
    if int_to_roman(total) != s:
        return None
    if not (1 <= total <= 3999):
        return None
    return total

def is_valid_decimal(nstr):
    if not nstr:
        return False
    if not nstr.isdigit():
        return False
    if len(nstr) > 1 and nstr[0] == '0':
        return False
    return True

def process_line(line):
    tokens = line.split(" ")
    # Tokens separated by single spaces: no empty tokens allowed
    if any(t == "" for t in tokens):
        return "ERR"
    cmd = tokens[0]
    if cmd == "toroman":
        if len(tokens) != 2:
            return "ERR"
        arg = tokens[1]
        if not is_valid_decimal(arg):
            return "ERR"
        n = int(arg)
        r = int_to_roman(n)
        if r is None:
            return "ERR"
        return r
    elif cmd == "fromroman":
        if len(tokens) != 2:
            return "ERR"
        v = roman_to_int(tokens[1])
        if v is None:
            return "ERR"
        return str(v)
    elif cmd == "add":
        if len(tokens) != 3:
            return "ERR"
        a = roman_to_int(tokens[1])
        b = roman_to_int(tokens[2])
        if a is None or b is None:
            return "ERR"
        total = a + b
        r = int_to_roman(total)
        if r is None:
            return "ERR"
        return r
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

    # fromroman canonical
    assert roman_to_int("XIV") == 14
    assert roman_to_int("MCMXCIV") == 1994
    assert roman_to_int("I") == 1
    assert roman_to_int("MMMCMXCIX") == 3999

    # fromroman invalid forms
    assert roman_to_int("IIII") is None
    assert roman_to_int("IC") is None
    assert roman_to_int("VX") is None
    assert roman_to_int("MMMM") is None
    assert roman_to_int("xiv") is None
    assert roman_to_int("") is None
    assert roman_to_int("ABC") is None

    # decimal validation
    assert is_valid_decimal("1994") is True
    assert is_valid_decimal("0") is True
    assert is_valid_decimal("01") is False
    assert is_valid_decimal("-5") is False
    assert is_valid_decimal("+5") is False
    assert is_valid_decimal("") is False
    assert is_valid_decimal("12a") is False

    # process_line examples
    assert process_line("toroman 1994") == "MCMXCIV"
    assert process_line("fromroman XIV") == "14"
    assert process_line("fromroman IIII") == "ERR"
    assert process_line("add X V") == "XV"

    # add edge cases
    assert process_line("add I I") == "II"
    assert process_line("add MMM MMM") == "ERR"  # 6000 out of range
    assert process_line("add MMMCMXCIX I") == "ERR"  # 4000 out of range
    assert process_line("add MMMCMXCVIII I") == "MMMCMXCIX"
    # invalid add args
    assert process_line("add IIII V") == "ERR"
    assert process_line("add X") == "ERR"
    # unknown command
    assert process_line("foo 1") == "ERR"
    assert process_line("toroman") == "ERR"
    assert process_line("toroman 0") == "ERR"
    assert process_line("toroman 4000") == "ERR"
    assert process_line("toroman 01") == "ERR"
    assert process_line("toroman -1") == "ERR"
    # double space -> empty token
    assert process_line("toroman  1") == "ERR"

def main():
    out_lines = []
    for line in sys.stdin:
        line = line.rstrip("\n")
        if line.strip() == "":
            continue
        out_lines.append(process_line(line))
    sys.stdout.write("\n".join(out_lines))
    if out_lines:
        sys.stdout.write("\n")

if __name__ == "__main__":
    selftest()
    main()
