import sys

def toroman(n: int) -> str:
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

def fromroman(s: str) -> int:
    if not isinstance(s, str) or s == "":
        raise ValueError
    vals = {
        'I': 1, 'V': 5, 'X': 10, 'L': 50,
        'C': 100, 'D': 500, 'M': 1000
    }
    total = 0
    prev = 0
    for ch in reversed(s):
        if ch not in vals:
            raise ValueError
        v = vals[ch]
        if v < prev:
            total -= v
        else:
            total += v
            prev = v
    if not (1 <= total <= 3999):
        raise ValueError
    if toroman(total) != s:
        raise ValueError
    return total

def parse_positive_int(tok: str) -> int:
    if not tok or not tok.isdigit():
        raise ValueError
    if len(tok) > 1 and tok[0] == '0':
        raise ValueError
    n = int(tok)
    if not (1 <= n <= 3999):
        raise ValueError
    return n

def process(line: str) -> str:
    tokens = line.split(' ')
    if any(t == '' for t in tokens):
        return "ERR"
    cmd = tokens[0]
    try:
        if cmd == "toroman":
            if len(tokens) != 2:
                return "ERR"
            n = parse_positive_int(tokens[1])
            return toroman(n)
        elif cmd == "fromroman":
            if len(tokens) != 2:
                return "ERR"
            return str(fromroman(tokens[1]))
        elif cmd == "add":
            if len(tokens) != 3:
                return "ERR"
            a = fromroman(tokens[1])
            b = fromroman(tokens[2])
            total = a + b
            if not (1 <= total <= 3999):
                return "ERR"
            return toroman(total)
        else:
            return "ERR"
    except ValueError:
        return "ERR"

def selftest() -> None:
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
    assert toroman(1000) == "M"
    assert toroman(500) == "D"
    assert toroman(50) == "L"
    assert toroman(10) == "X"
    assert toroman(5) == "V"

    # fromroman valid
    assert fromroman("I") == 1
    assert fromroman("IV") == 4
    assert fromroman("MCMXCIV") == 1994
    assert fromroman("MMMCMXCIX") == 3999
    assert fromroman("XIV") == 14

    # fromroman invalid canonical / syntax
    for bad in ["IIII", "IC", "VX", "MMMM", "xiv", "", "ABC", "IM", "XM"]:
        try:
            fromroman(bad)
            raise AssertionError(f"expected invalid: {bad}")
        except ValueError:
            pass

    # round-trip
    for n in [1, 2, 3, 4, 5, 9, 10, 40, 50, 90, 100, 400, 500, 900, 1000, 1994, 2024, 3999]:
        assert fromroman(toroman(n)) == n

    # parse_positive_int
    assert parse_positive_int("1") == 1
    assert parse_positive_int("3999") == 3999
    for bad in ["0", "4000", "01", "0001", "-1", "+1", "1.0", "", " 1", "1a"]:
        try:
            parse_positive_int(bad)
            raise AssertionError(f"expected invalid int: {bad}")
        except ValueError:
            pass

    # process examples
    assert process("toroman 1994") == "MCMXCIV"
    assert process("fromroman XIV") == "14"
    assert process("fromroman IIII") == "ERR"
    assert process("add X V") == "XV"

    # process edge cases
    assert process("toroman 0") == "ERR"
    assert process("toroman 4000") == "ERR"
    assert process("toroman 01") == "ERR"
    assert process("toroman -1") == "ERR"
    assert process("fromroman xiv") == "ERR"
    assert process("fromroman MMMM") == "ERR"
    assert process("add MMMCMXCIX I") == "ERR"  # 4000 out of range
    assert process("add I I") == "II"
    assert process("add MMMCMXCIX") == "ERR"  # wrong arity
    assert process("foo 1") == "ERR"
    assert process("") == "ERR"
    assert process("toroman 1 2") == "ERR"
    assert process("toroman  1") == "ERR"  # double space -> empty token
    assert process("fromroman") == "ERR"
    assert process("add X") == "ERR"
    assert process("add X V I") == "ERR"

def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == "":
            continue
        out.append(process(line))
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")

if __name__ == "__main__":
    selftest()
    main()
