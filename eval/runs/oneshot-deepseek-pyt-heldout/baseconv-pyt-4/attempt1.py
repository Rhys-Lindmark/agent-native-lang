import sys

DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"
LIMIT = 1 << 64


def parse_base(tok):
    if not tok:
        return None
    if not tok.isdigit():
        return None
    if len(tok) > 1 and tok[0] == '0':
        return None
    val = int(tok)
    if val < 2 or val > 36:
        return None
    return val


def parse_digits(d, base):
    if not d:
        return None
    value = 0
    for ch in d:
        if '0' <= ch <= '9':
            dv = ord(ch) - ord('0')
        elif 'a' <= ch <= 'z':
            dv = ord(ch) - ord('a') + 10
        elif 'A' <= ch <= 'Z':
            dv = ord(ch) - ord('A') + 10
        else:
            return None
        if dv >= base:
            return None
        value = value * base + dv
        if value >= LIMIT:
            # still need to validate remaining digits? The rule says invalid digit -> ERR
            # even if value >= 2^64. So continue scanning for invalid digits.
            # We can keep a flag but continue validating.
            pass
    return value


def to_base(value, base):
    if value == 0:
        return "0"
    out = []
    while value > 0:
        out.append(DIGITS[value % base])
        value //= base
    return ''.join(reversed(out))


def convert_line(line):
    parts = line.split(' ')
    if len(parts) != 3:
        return "ERR"
    f_tok, t_tok, d_tok = parts
    f = parse_base(f_tok)
    if f is None:
        return "ERR"
    t = parse_base(t_tok)
    if t is None:
        return "ERR"
    # Validate all digits first, then overflow check.
    if not d_tok:
        return "ERR"
    value = 0
    overflow = False
    for ch in d_tok:
        if '0' <= ch <= '9':
            dv = ord(ch) - ord('0')
        elif 'a' <= ch <= 'z':
            dv = ord(ch) - ord('a') + 10
        elif 'A' <= ch <= 'Z':
            dv = ord(ch) - ord('A') + 10
        else:
            return "ERR"
        if dv >= f:
            return "ERR"
        if not overflow:
            value = value * f + dv
            if value >= LIMIT:
                overflow = True
    if overflow:
        return "OVERFLOW"
    return to_base(value, t)


def selftest():
    # Base parsing rules
    assert parse_base("2") == 2
    assert parse_base("36") == 36
    assert parse_base("1") is None
    assert parse_base("37") is None
    assert parse_base("0") is None
    assert parse_base("02") is None
    assert parse_base("+2") is None
    assert parse_base("-2") is None
    assert parse_base("") is None
    assert parse_base("a") is None

    # Digit parsing / validation
    assert parse_digits("0", 2) == 0
    assert parse_digits("1010", 2) == 10
    assert parse_digits("Ff", 16) == 255
    assert parse_digits("ff", 16) == 255
    assert parse_digits("z", 36) == 35
    assert parse_digits("Z", 36) == 35
    assert parse_digits("2", 2) is None
    assert parse_digits("g", 16) is None
    assert parse_digits("", 10) is None
    assert parse_digits("!", 10) is None

    # to_base
    assert to_base(0, 2) == "0"
    assert to_base(10, 2) == "1010"
    assert to_base(255, 10) == "255"
    assert to_base(255, 16) == "ff"
    assert to_base(35, 36) == "z"

    # convert_line examples
    assert convert_line("10 2 10") == "1010"
    assert convert_line("16 10 Ff") == "255"
    assert convert_line("10 16 18446744073709551616") == "OVERFLOW"
    assert convert_line("2 10 102") == "ERR"

    # Token count
    assert convert_line("10 2") == "ERR"
    assert convert_line("10 2 10 5") == "ERR"
    assert convert_line("") == "ERR"

    # F/T checked before D
    assert convert_line("1 10 123") == "ERR"
    assert convert_line("10 1 123") == "ERR"
    assert convert_line("1 1 zzz") == "ERR"
    assert convert_line("10 10 z") == "ERR"

    # Invalid digit beats overflow
    assert convert_line("2 10 11111111111111111111111111111111111111111111111111111111111111112") == "ERR"

    # Leading zeros allowed
    assert convert_line("10 10 0000123") == "123"
    assert convert_line("2 10 0000") == "0"

    # Boundary: 2^64 - 1 is fine, 2^64 overflows
    maxv = LIMIT - 1
    assert convert_line("10 10 " + str(maxv)) == str(maxv)
    assert convert_line("10 10 " + str(LIMIT)) == "OVERFLOW"
    assert convert_line("10 10 " + str(LIMIT + 5)) == "OVERFLOW"

    # Case-insensitive digits
    assert convert_line("16 2 A") == "1010"
    assert convert_line("16 2 a") == "1010"

    # Zero
    assert convert_line("10 36 0") == "0"
    assert convert_line("36 10 z") == "35"


def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    # If input ends with newline, last element is empty; drop trailing empty line only if present
    if lines and lines[-1] == '':
        lines = lines[:-1]
    out = []
    for line in lines:
        out.append(convert_line(line))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == "__main__":
    selftest()
    main()
