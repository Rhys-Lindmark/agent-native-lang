import sys

VALUES = [
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
]

ROMAN_TO_VAL = {sym: val for val, sym in VALUES}


def to_roman(n):
    if not (1 <= n <= 3999):
        return None
    out = []
    for val, sym in VALUES:
        while n >= val:
            out.append(sym)
            n -= val
    return "".join(out)


def from_roman(s):
    if not s or not s.isascii() or not s.isalpha() or s != s.upper():
        return None
    # Parse greedily using canonical tokens
    i = 0
    total = 0
    n = len(s)
    while i < n:
        if i + 1 < n and s[i:i+2] in ROMAN_TO_VAL:
            total += ROMAN_TO_VAL[s[i:i+2]]
            i += 2
        elif s[i] in ROMAN_TO_VAL:
            total += ROMAN_TO_VAL[s[i]]
            i += 1
        else:
            return None
    if not (1 <= total <= 3999):
        return None
    if to_roman(total) != s:
        return None
    return total


def is_valid_decimal(n_str):
    if not n_str:
        return False
    if not n_str.isascii() or not n_str.isdigit():
        return False
    if len(n_str) > 1 and n_str[0] == '0':
        return False
    return True


def process_line(line):
    tokens = line.split(" ")
    if not tokens or tokens == [""]:
        return None  # blank line
    cmd = tokens[0]
    if cmd == "toroman":
        if len(tokens) != 2:
            return "ERR"
        n_str = tokens[1]
        if not is_valid_decimal(n_str):
            return "ERR"
        n = int(n_str)
        r = to_roman(n)
        return r if r is not None else "ERR"
    elif cmd == "fromroman":
        if len(tokens) != 2:
            return "ERR"
        v = from_roman(tokens[1])
        return str(v) if v is not None else "ERR"
    elif cmd == "add":
        if len(tokens) != 3:
            return "ERR"
        a = from_roman(tokens[1])
        b = from_roman(tokens[2])
        if a is None or b is None:
            return "ERR"
        total = a + b
        r = to_roman(total)
        return r if r is not None else "ERR"
    else:
        return "ERR"


def selftest():
    # to_roman basics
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

    # from_roman valid
    assert from_roman("I") == 1
    assert from_roman("IV") == 4
    assert from_roman("MCMXCIV") == 1994
    assert from_roman("MMMCMXCIX") == 3999

    # from_roman invalid canonical forms
    assert from_roman("IIII") is None
    assert from_roman("IC") is None
    assert from_roman("VX") is None
    assert from_roman("MMMM") is None
    assert from_roman("xiv") is None
    assert from_roman("") is None
    assert from_roman("ABC") is None

    # decimal validation
    assert is_valid_decimal("1994")
    assert not is_valid_decimal("01994")
    assert not is_valid_decimal("+5")
    assert not is_valid_decimal("-5")
    assert not is_valid_decimal("")
    assert not is_valid_decimal("12a")

    # process_line
    assert process_line("toroman 1994") == "MCMXCIV"
    assert process_line("fromroman XIV") == "14"
    assert process_line("fromroman IIII") == "ERR"
    assert process_line("add X V") == "XV"
    assert process_line("toroman 0") == "ERR"
    assert process_line("toroman 4000") == "ERR"
    assert process_line("toroman 01994") == "ERR"
    assert process_line("add MMMCMXCIX I") == "ERR"
    assert process_line("fromroman mcmxciv") == "ERR"
    assert process_line("foo 1") == "ERR"
    assert process_line("toroman") == "ERR"
    assert process_line("toroman 1 2") == "ERR"
    assert process_line("add X") == "ERR"
    assert process_line("add X Y") == "ERR"
    assert process_line("") is None


def main():
    data = sys.stdin.read()
    lines = data.split("\n")
    out = []
    for line in lines:
        if line.strip() == "":
            continue
        res = process_line(line)
        if res is not None:
            out.append(res)
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    selftest()
    main()
