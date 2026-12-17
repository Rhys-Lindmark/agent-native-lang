import sys

VALUES = [
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
]

def toroman(n):
    if not isinstance(n, int) or n < 1 or n > 3999:
        return None
    out = []
    for v, s in VALUES:
        while n >= v:
            out.append(s)
            n -= v
    return "".join(out)

def fromroman(s):
    if not isinstance(s, str) or not s:
        return None
    total = 0
    i = 0
    for v, sym in VALUES:
        while s.startswith(sym, i):
            total += v
            i += len(sym)
    if i != len(s):
        return None
    if total < 1 or total > 3999:
        return None
    if toroman(total) != s:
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
    if not tokens or tokens == [""]:
        return None
    cmd = tokens[0]
    if cmd == "toroman" and len(tokens) == 2:
        nstr = tokens[1]
        if not is_valid_decimal(nstr):
            return "ERR"
        n = int(nstr)
        r = toroman(n)
        return r if r is not None else "ERR"
    elif cmd == "fromroman" and len(tokens) == 2:
        v = fromroman(tokens[1])
        return str(v) if v is not None else "ERR"
    elif cmd == "add" and len(tokens) == 3:
        a = fromroman(tokens[1])
        b = fromroman(tokens[2])
        if a is None or b is None:
            return "ERR"
        total = a + b
        r = toroman(total)
        return r if r is not None else "ERR"
    else:
        return "ERR"

def selftest():
    # toroman basics
    assert toroman(1) == "I"
    assert toroman(4) == "IV"
    assert toroman(9) == "IX"
    assert toroman(14) == "XIV"
    assert toroman(40) == "XL"
    assert toroman(90) == "XC"
    assert toroman(400) == "CD"
    assert toroman(900) == "CM"
    assert toroman(1994) == "MCMXCIV"
    assert toroman(3999) == "MMMCMXCIX"
    assert toroman(0) is None
    assert toroman(4000) is None
    # fromroman valid
    assert fromroman("I") == 1
    assert fromroman("XIV") == 14
    assert fromroman("MCMXCIV") == 1994
    assert fromroman("MMMCMXCIX") == 3999
    # fromroman invalid
    assert fromroman("IIII") is None
    assert fromroman("IC") is None
    assert fromroman("VX") is None
    assert fromroman("MMMM") is None
    assert fromroman("xiv") is None
    assert fromroman("") is None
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
    assert process_line("add MMMCMXCIX I") == "ERR"
    assert process_line("toroman 0") == "ERR"
    assert process_line("toroman 4000") == "ERR"
    assert process_line("toroman 01") == "ERR"
    assert process_line("toroman") == "ERR"
    assert process_line("foo") == "ERR"
    assert process_line("add X") == "ERR"
    assert process_line("add X Y") == "ERR"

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
    selftest()
    main()
