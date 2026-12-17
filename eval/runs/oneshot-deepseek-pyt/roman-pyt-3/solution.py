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
    for value, sym in ROMAN_VALUES:
        while n >= value:
            out.append(sym)
            n -= value
    return "".join(out)

def roman_to_int(s):
    if not isinstance(s, str) or not s:
        return None
    if not all('A' <= c <= 'Z' for c in s):
        return None
    total = 0
    i = 0
    # Greedy parse using ROMAN_VALUES; must consume exactly and match canonical form
    for value, sym in ROMAN_VALUES:
        while s.startswith(sym, i):
            total += value
            i += len(sym)
    if i != len(s):
        return None
    if not (1 <= total <= 3999):
        return None
    if int_to_roman(total) != s:
        return None
    return total

def is_valid_decimal(s):
    if not s:
        return False
    if not all('0' <= c <= '9' for c in s):
        return False
    if s[0] == '0':
        return False
    return True

def process_line(line):
    tokens = line.split(' ')
    if any(t == '' for t in tokens):
        return "ERR"
    if not tokens or tokens[0] == '':
        return "ERR"
    cmd = tokens[0]
    if cmd == "toroman":
        if len(tokens) != 2:
            return "ERR"
        n_str = tokens[1]
        if not is_valid_decimal(n_str):
            return "ERR"
        n = int(n_str)
        r = int_to_roman(n)
        return r if r is not None else "ERR"
    elif cmd == "fromroman":
        if len(tokens) != 2:
            return "ERR"
        v = roman_to_int(tokens[1])
        return str(v) if v is not None else "ERR"
    elif cmd == "add":
        if len(tokens) != 3:
            return "ERR"
        a = roman_to_int(tokens[1])
        b = roman_to_int(tokens[2])
        if a is None or b is None:
            return "ERR"
        total = a + b
        r = int_to_roman(total)
        return r if r is not None else "ERR"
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
    assert roman_to_int("ABC") is None
    assert roman_to_int("I I") is None
    # decimal validation
    assert is_valid_decimal("1994")
    assert not is_valid_decimal("01994")
    assert not is_valid_decimal("")
    assert not is_valid_decimal("-1")
    assert not is_valid_decimal("1a")
    # process_line examples
    assert process_line("toroman 1994") == "MCMXCIV"
    assert process_line("fromroman XIV") == "14"
    assert process_line("fromroman IIII") == "ERR"
    assert process_line("add X V") == "XV"
    # add edge cases
    assert process_line("add MMMCMXCIX I") == "ERR"  # 4000 out of range
    assert process_line("add I MMMCMXCIX") == "ERR"
    assert process_line("add MMMCMXCIX MMMCMXCIX") == "ERR"
    assert process_line("add I I") == "II"
    # command errors
    assert process_line("toroman") == "ERR"
    assert process_line("toroman 1 2") == "ERR"
    assert process_line("fromroman") == "ERR"
    assert process_line("fromroman I X") == "ERR"
    assert process_line("add I") == "ERR"
    assert process_line("bogus 1") == "ERR"
    assert process_line("") == "ERR"
    assert process_line("toroman 0") == "ERR"
    assert process_line("toroman 4000") == "ERR"

if __name__ == "__main__":
    data = sys.stdin.read()
    lines = data.splitlines()
    out_lines = []
    for line in lines:
        if line.strip() == "":
            continue
        out_lines.append(process_line(line))
    sys.stdout.write("\n".join(out_lines))
    if out_lines:
        sys.stdout.write("\n")
