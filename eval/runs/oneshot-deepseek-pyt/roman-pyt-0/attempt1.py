import sys

ROMAN_VALUES = [
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
]


def to_roman(n):
    """Convert integer 1..3999 to canonical Roman numeral."""
    if not isinstance(n, int) or isinstance(n, bool):
        return None
    if n < 1 or n > 3999:
        return None
    parts = []
    for val, sym in ROMAN_VALUES:
        while n >= val:
            parts.append(sym)
            n -= val
    return "".join(parts)


def from_roman(s):
    """Convert canonical Roman numeral string to integer; None if invalid."""
    if not isinstance(s, str) or not s:
        return None
    # Must be exactly a canonical numeral for some value in 1..3999.
    # Parse greedily and verify round-trip.
    i = 0
    total = 0
    for val, sym in ROMAN_VALUES:
        while s.startswith(sym, i):
            total += val
            i += len(sym)
    if i != len(s):
        return None
    if total < 1 or total > 3999:
        return None
    # Verify canonical form matches exactly.
    if to_roman(total) != s:
        return None
    return total


def is_valid_int_token(tok):
    if not tok:
        return False
    if not tok.isdigit():
        return False
    if len(tok) > 1 and tok[0] == '0':
        return False
    return True


def process_line(line):
    tokens = line.split(" ")
    # Tokens separated by single spaces; no empty tokens allowed.
    if any(t == "" for t in tokens):
        return "ERR"
    if not tokens:
        return "ERR"
    cmd = tokens[0]
    if cmd == "toroman":
        if len(tokens) != 2:
            return "ERR"
        ntok = tokens[1]
        if not is_valid_int_token(ntok):
            return "ERR"
        n = int(ntok)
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
    # toroman basics
    assert to_roman(1) == "I"
    assert to_roman(4) == "IV"
    assert to_roman(9) == "IX"
    assert to_roman(40) == "XL"
    assert to_roman(90) == "XC"
    assert to_roman(400) == "CD"
    assert to_roman(900) == "CM"
    assert to_roman(1994) == "MCMXCIV"
    assert to_roman(3999) == "MMMCMXCIX"
    # toroman out of range
    assert to_roman(0) is None
    assert to_roman(4000) is None

    # fromroman valid
    assert from_roman("I") == 1
    assert from_roman("IV") == 4
    assert from_roman("MCMXCIV") == 1994
    assert from_roman("MMMCMXCIX") == 3999

    # fromroman invalid forms
    assert from_roman("IIII") is None
    assert from_roman("IC") is None
    assert from_roman("VX") is None
    assert from_roman("MMMM") is None
    assert from_roman("xiv") is None
    assert from_roman("") is None
    assert from_roman("IL") is None
    assert from_roman("XM") is None
    assert from_roman("IIX") is None

    # process_line examples and edge cases
    assert process_line("toroman 1994") == "MCMXCIV"
    assert process_line("fromroman XIV") == "14"
    assert process_line("fromroman IIII") == "ERR"
    assert process_line("add X V") == "XV"
    # add out of range
    assert process_line("add MMM MMM") == "ERR"
    assert process_line("add MMMCMXCIX I") == "ERR"
    # add valid near boundary
    assert process_line("add MMMCMXCVIII I") == "MMMCMXCIX"
    # invalid int tokens
    assert process_line("toroman 0") == "ERR"
    assert process_line("toroman 4000") == "ERR"
    assert process_line("toroman 019") == "ERR"
    assert process_line("toroman +5") == "ERR"
    assert process_line("toroman -5") == "ERR"
    assert process_line("toroman 1.0") == "ERR"
    assert process_line("toroman 1 2") == "ERR"
    # unknown command
    assert process_line("foo 1") == "ERR"
    assert process_line("") == "ERR"
    # invalid fromroman in add
    assert process_line("add IIII V") == "ERR"
    assert process_line("add X xiv") == "ERR"


def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip("\n")
        if line.strip() == "":
            continue
        out.append(process_line(line))
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
