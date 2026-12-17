import sys

LIMIT = 1 << 64


def parse_base(tok):
    if not tok:
        return None
    if not tok.isdigit():
        return None
    if len(tok) > 1 and tok[0] == '0':
        return None
    try:
        v = int(tok)
    except ValueError:
        return None
    if v < 2 or v > 36:
        return None
    return v


def digit_value(ch):
    if '0' <= ch <= '9':
        return ord(ch) - ord('0')
    if 'a' <= ch <= 'z':
        return ord(ch) - ord('a') + 10
    if 'A' <= ch <= 'Z':
        return ord(ch) - ord('A') + 10
    return -1


def convert_line(line):
    tokens = line.split(' ')
    if len(tokens) != 3:
        return "ERR"
    f_tok, t_tok, d_tok = tokens
    f = parse_base(f_tok)
    t = parse_base(t_tok)
    if f is None or t is None:
        return "ERR"
    if not d_tok:
        return "ERR"
    value = 0
    for ch in d_tok:
        dv = digit_value(ch)
        if dv < 0 or dv >= f:
            return "ERR"
        value = value * f + dv
        if value >= LIMIT:
            # keep scanning to check all digits validity
            # but we still need to validate remaining digits
            pass
    # Re-validate fully in case of overflow short-circuit (we didn't short-circuit)
    # value computed fully; but big ints fine in Python.
    if value >= LIMIT:
        return "OVERFLOW"
    return to_base(value, t)


def to_base(value, base):
    if value == 0:
        return "0"
    digits = []
    while value > 0:
        rem = value % base
        if rem < 10:
            digits.append(chr(ord('0') + rem))
        else:
            digits.append(chr(ord('a') + rem - 10))
        value //= base
    digits.reverse()
    return ''.join(digits)


def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line == '':
            continue
        out.append(convert_line(line))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


def selftest():
    # Rule: exactly three tokens
    assert convert_line("10 2") == "ERR"
    assert convert_line("10 2 10 5") == "ERR"
    assert convert_line("") == "ERR"
    # Rule: F and T must be 2..36, no sign, no leading zeros
    assert convert_line("1 2 10") == "ERR"
    assert convert_line("37 2 10") == "ERR"
    assert convert_line("+10 2 10") == "ERR"
    assert convert_line("010 2 10") == "ERR"
    assert convert_line("10 02 10") == "ERR"
    assert convert_line("2 36 10") == "1010"
    # Rule: check F and T before D
    assert convert_line("1 2 Z") == "ERR"
    # Rule: D digits valid in base F (letters either case)
    assert convert_line("10 2 102") == "ERR"
    assert convert_line("16 10 Ff") == "255"
    assert convert_line("16 10 ff") == "255"
    assert convert_line("16 10 FF") == "255"
    assert convert_line("2 10 1010") == "10"
    assert convert_line("10 2 10") == "1010"
    # Rule: leading zeros allowed
    assert convert_line("10 2 0010") == "1010"
    assert convert_line("10 10 000") == "0"
    # Rule: overflow
    assert convert_line("10 16 18446744073709551616") == "OVERFLOW"
    assert convert_line("10 10 18446744073709551615") == "18446744073709551615"
    assert convert_line("10 10 18446744073709551616") == "OVERFLOW"
    # Rule: invalid digit takes priority over overflow
    assert convert_line("10 10 18446744073709551616X") == "ERR"
    # Rule: zero prints 0
    assert convert_line("2 10 0") == "0"
    assert convert_line("36 36 0") == "0"
    # Rule: lowercase output
    assert convert_line("10 16 255") == "ff"
    assert convert_line("10 36 35") == "z"
    assert convert_line("36 10 z") == "35"
    # Rule: base 2..36 edge
    assert convert_line("2 2 1") == "1"
    assert convert_line("36 2 z") == "100011"
    # to_base / digit_value sanity
    assert to_base(0, 2) == "0"
    assert to_base(255, 16) == "ff"
    assert digit_value('a') == 10
    assert digit_value('Z') == 35
    assert digit_value('!') == -1
    assert parse_base("2") == 2
    assert parse_base("36") == 36
    assert parse_base("0") is None
    assert parse_base("00") is None


if __name__ == "__main__":
    selftest()
    main()
