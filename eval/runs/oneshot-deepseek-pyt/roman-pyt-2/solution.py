import sys

VALUES = [
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
]


def to_roman(n: int) -> str:
    if not isinstance(n, int) or isinstance(n, bool) or n < 1 or n > 3999:
        raise ValueError("out of range")
    out = []
    for value, sym in VALUES:
        while n >= value:
            out.append(sym)
            n -= value
    return "".join(out)


def from_roman(s: str) -> int:
    if not isinstance(s, str) or not s:
        raise ValueError("invalid")
    # Must be canonical: parse then re-render must match exactly
    total = 0
    i = 0
    length = len(s)
    for value, sym in VALUES:
        while s.startswith(sym, i):
            total += value
            i += len(sym)
            if i > length:
                raise ValueError("invalid")
    if i != length:
        raise ValueError("invalid")
    if total < 1 or total > 3999:
        raise ValueError("invalid")
    if to_roman(total) != s:
        raise ValueError("invalid")
    return total


def is_valid_uint(tok: str) -> bool:
    if not tok:
        return False
    if not tok.isdigit():
        return False
    if tok[0] == "0":
        return False
    return True


def process_line(line: str) -> str:
    tokens = line.split(" ")
    if any(t == "" for t in tokens):
        return "ERR"
    cmd = tokens[0]
    try:
        if cmd == "toroman":
            if len(tokens) != 2:
                return "ERR"
            arg = tokens[1]
            if not is_valid_uint(arg):
                return "ERR"
            n = int(arg)
            if n < 1 or n > 3999:
                return "ERR"
            return to_roman(n)
        elif cmd == "fromroman":
            if len(tokens) != 2:
                return "ERR"
            return str(from_roman(tokens[1]))
        elif cmd == "add":
            if len(tokens) != 3:
                return "ERR"
            a = from_roman(tokens[1])
            b = from_roman(tokens[2])
            total = a + b
            if total < 1 or total > 3999:
                return "ERR"
            return to_roman(total)
        else:
            return "ERR"
    except ValueError:
        return "ERR"


def selftest() -> None:
    # toroman basics and subtractive forms
    assert to_roman(1) == "I"
    assert to_roman(4) == "IV"
    assert to_roman(9) == "IX"
    assert to_roman(40) == "XL"
    assert to_roman(90) == "XC"
    assert to_roman(400) == "CD"
    assert to_roman(900) == "CM"
    assert to_roman(1994) == "MCMXCIV"
    assert to_roman(3999) == "MMMCMXCIX"

    # fromroman valid
    assert from_roman("I") == 1
    assert from_roman("IV") == 4
    assert from_roman("MCMXCIV") == 1994
    assert from_roman("MMMCMXCIX") == 3999

    # fromroman invalid non-canonical / bad
    for bad in ["IIII", "IC", "VX", "MMMM", "xiv", "IIX", "VV", "", "ABC", "MCMC"]:
        try:
            from_roman(bad)
            assert False, f"expected failure for {bad!r}"
        except ValueError:
            pass

    # toroman range
    for bad_n in [0, -1, 4000]:
        try:
            to_roman(bad_n)
            assert False
        except ValueError:
            pass

    # process_line commands
    assert process_line("toroman 1994") == "MCMXCIV"
    assert process_line("fromroman XIV") == "14"
    assert process_line("fromroman IIII") == "ERR"
    assert process_line("add X V") == "XV"
    assert process_line("add MMMM V") == "ERR"  # invalid input numeral
    assert process_line("add MMMCMXCIX I") == "ERR"  # overflow
    assert process_line("add MMMCMXCVIII I") == "MMMCMXCIX"
    assert process_line("toroman 0") == "ERR"
    assert process_line("toroman 4000") == "ERR"
    assert process_line("toroman 01") == "ERR"
    assert process_line("toroman +5") == "ERR"
    assert process_line("fromroman xiv") == "ERR"
    assert process_line("unknown X") == "ERR"
    assert process_line("toroman") == "ERR"
    assert process_line("toroman 1 2") == "ERR"
    assert process_line("add X") == "ERR"
    assert process_line("add X V I") == "ERR"
    assert process_line("toroman  5") == "ERR"
    assert process_line("") == "ERR"


def main() -> None:
    out_lines = []
    for raw in sys.stdin.read().splitlines():
        if raw.strip() == "":
            continue
        out_lines.append(process_line(raw))
    sys.stdout.write("\n".join(out_lines))
    if out_lines:
        sys.stdout.write("\n")


if __name__ == "__main__":
    selftest()
    main()
