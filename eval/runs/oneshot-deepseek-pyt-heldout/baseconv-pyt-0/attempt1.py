import sys

DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"
LIMIT = 1 << 64


def parse_base(tok):
    if not tok or not tok.isdigit():
        return None
    if len(tok) > 1 and tok[0] == '0':
        return None
    try:
        v = int(tok, 10)
    except ValueError:
        return None
    if v < 2 or v > 36:
        return None
    return v


def parse_value(tok, base):
    if not tok:
        return None
    val = 0
    for ch in tok:
        if '0' <= ch <= '9':
            d = ord(ch) - 48
        elif 'a' <= ch <= 'z':
            d = ord(ch) - 97 + 10
        elif 'A' <= ch <= 'Z':
            d = ord(ch) - 65 + 10
        else:
            return None
        if d >= base:
            return None
        val = val * base + d
        if val >= LIMIT:
            # keep going to validate remaining digits
            pass
    return val


def to_base(value, base):
    if value == 0:
        return "0"
    out = []
    while value > 0:
        out.append(DIGITS[value % base])
        value //= base
    return "".join(reversed(out))


def convert_line(line):
    tokens = line.split(' ')
    # single spaces only means split(' ') is exact; but must ensure no empty tokens
    if len(tokens) != 3:
        return "ERR"
    f_tok, t_tok, d_tok = tokens
    if f_tok == '' or t_tok == '' or d_tok == '':
        return "ERR"
    f = parse_base(f_tok)
    if f is None:
        return "ERR"
    t = parse_base(t_tok)
    if t is None:
        return "ERR"
    v = parse_value(d_tok, f)
    if v is None:
        return "ERR"
    if v >= LIMIT:
        return "OVERFLOW"
    return to_base(v, t)


def selftest():
    # Examples
    assert convert_line("10 2 10") == "1010"
    assert convert_line("16 10 Ff") == "255"
    assert convert_line("10 16 18446744073709551616") == "OVERFLOW"
    assert convert_line("2 10 102") == "ERR"

    # Base validation: range 2..36
    assert convert_line("1 10 0") == "ERR"
    assert convert_line("37 10 0") == "ERR"
    assert convert_line("10 1 0") == "ERR"
    assert convert_line("10 37 0") == "ERR"
    assert convert_line("2 36 0") == "0"
    assert convert_line("36 2 0") == "0"

    # Base token: no sign, no leading zeros
    assert convert_line("+2 10 0") == "ERR"
    assert convert_line("-2 10 0") == "ERR"
    assert convert_line("02 10 0") == "ERR"
    assert convert_line("10 +2 0") == "ERR"
    assert convert_line("10 02 0") == "ERR"
    assert convert_line("10 10 00") == "0"
    assert convert_line("10 10 000") == "0"

    # F checked before T before D
    assert convert_line("1 1 x") == "ERR"
    assert convert_line("10 1 x") == "ERR"
    assert convert_line("1 10 x") == "ERR"

    # Invalid digit in D -> ERR even if overflow
    assert convert_line("10 10 999999999999999999999999999999") == "OVERFLOW"
    assert convert_line("10 10 99999999999999999999999999999x") == "ERR"
    assert convert_line("2 10 102") == "ERR"
    assert convert_line("16 10 G") == "ERR"
    assert convert_line("16 10 g") == "ERR"

    # Case insensitivity
    assert convert_line("16 10 a") == "10"
    assert convert_line("16 10 A") == "10"
    assert convert_line("16 10 fF") == "255"
    assert convert_line("36 10 z") == "35"
    assert convert_line("36 10 Z") == "35"

    # Leading zeros in D allowed
    assert convert_line("10 2 00010") == "1010"
    assert convert_line("16 10 00Ff") == "255"

    # Zero prints 0
    assert convert_line("10 10 0") == "0"
    assert convert_line("10 36 000") == "0"

    # Boundary: 2^64 - 1 ok, 2^64 overflow
    assert convert_line("10 10 18446744073709551615") == "18446744073709551615"
    assert convert_line("10 10 18446744073709551616") == "OVERFLOW"
    assert convert_line("10 10 18446744073709551617") == "OVERFLOW"
    assert convert_line("2 10 1" + "0" * 64) == "OVERFLOW"
    assert convert_line("2 10 " + "1" * 64) == "18446744073709551615"

    # Base 36 output lowercase
    assert convert_line("10 36 35") == "z"
    assert convert_line("10 36 36") == "10"
    assert convert_line("36 36 Zz") == "zz"

    # Token count
    assert convert_line("10 2") == "ERR"
    assert convert_line("10 2 10 extra") == "ERR"
    assert convert_line("10  2 10") == "ERR"
    assert convert_line(" 10 2 10") == "ERR"
    assert convert_line("10 2 10 ") == "ERR"
    assert convert_line("") == "ERR"

    # Non-digit junk in base
    assert convert_line("1a 10 0") == "ERR"
    assert convert_line("10 1a 0") == "ERR"
    assert convert_line("10 10 1_0") == "ERR"

    # Large valid conversions
    assert convert_line("2 16 " + "1" * 64) == "ffffffffffffffff"
    assert convert_line("16 2 ffffffffffffffff") == "1" * 64


def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    # If input ends with newline, last element is empty; drop only that trailing empty
    if lines and lines[-1] == '':
        lines.pop()
    out = []
    for line in lines:
        out.append(convert_line(line))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == "__main__":
    main()
