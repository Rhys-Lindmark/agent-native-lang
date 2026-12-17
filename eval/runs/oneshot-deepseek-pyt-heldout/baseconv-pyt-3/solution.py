import sys

def parse_base(s):
    """Return int value if s is a valid base spec (2..36, no sign/leading zeros), else None."""
    if not s:
        return None
    if len(s) > 1 and s[0] == '0':
        return None
    for ch in s:
        if ch < '0' or ch > '9':
            return None
    v = int(s)
    if v < 2 or v > 36:
        return None
    return v

def digit_value(ch):
    """Return numeric value of a digit char in 0..35, or -1 if invalid."""
    if '0' <= ch <= '9':
        return ord(ch) - ord('0')
    if 'a' <= ch <= 'z':
        return ord(ch) - ord('a') + 10
    if 'A' <= ch <= 'Z':
        return ord(ch) - ord('A') + 10
    return -1

def parse_number(s, base):
    """Parse D in given base. Return int value, or None if invalid digits."""
    if not s:
        return None
    val = 0
    for ch in s:
        d = digit_value(ch)
        if d < 0 or d >= base:
            return None
        val = val * base + d
    return val

def to_base(value, base):
    """Convert non-negative int to string in given base, lowercase, no leading zeros."""
    if value == 0:
        return "0"
    digits = "0123456789abcdefghijklmnopqrstuvwxyz"
    out = []
    while value > 0:
        out.append(digits[value % base])
        value //= base
    out.reverse()
    return "".join(out)

LIMIT = 1 << 64

def process_line(line):
    parts = line.split(' ')
    if len(parts) != 3:
        return "ERR"
    f_str, t_str, d_str = parts
    f = parse_base(f_str)
    if f is None:
        return "ERR"
    t = parse_base(t_str)
    if t is None:
        return "ERR"
    val = parse_number(d_str, f)
    if val is None:
        return "ERR"
    if val >= LIMIT:
        return "OVERFLOW"
    return to_base(val, t)

def selftest():
    # Base validation
    assert parse_base("2") == 2
    assert parse_base("36") == 36
    assert parse_base("1") is None
    assert parse_base("37") is None
    assert parse_base("0") is None
    assert parse_base("02") is None
    assert parse_base("+2") is None
    assert parse_base("-2") is None
    assert parse_base("") is None
    assert parse_base("2a") is None

    # Digit parsing
    assert parse_number("0", 2) == 0
    assert parse_number("1010", 2) == 10
    assert parse_number("Ff", 16) == 255
    assert parse_number("ff", 16) == 255
    assert parse_number("2", 2) is None
    assert parse_number("G", 16) is None
    assert parse_number("", 10) is None
    assert parse_number("000", 10) == 0

    # to_base
    assert to_base(0, 10) == "0"
    assert to_base(10, 2) == "1010"
    assert to_base(255, 16) == "ff"
    assert to_base(35, 36) == "z"
    assert to_base(36, 36) == "10"

    # process_line examples
    assert process_line("10 2 10") == "1010"
    assert process_line("16 10 Ff") == "255"
    assert process_line("10 16 18446744073709551616") == "OVERFLOW"
    assert process_line("2 10 102") == "ERR"

    # Edge cases
    assert process_line("10 10 0") == "0"
    assert process_line("10 10 00") == "0"
    assert process_line("2 2 0") == "0"
    assert process_line("10 2 18446744073709551615") == "1" * 64
    assert process_line("10 10 18446744073709551616") == "OVERFLOW"
    assert process_line("10 10 184467440737095516150") == "OVERFLOW"
    # invalid digit before overflow check
    assert process_line("10 10 1844674407370955161a") == "ERR"
    # invalid base before digit check
    assert process_line("1 10 5") == "ERR"
    assert process_line("10 37 5") == "ERR"
    assert process_line("10 2") == "ERR"
    assert process_line("10 2 10 extra") == "ERR"
    assert process_line("") == "ERR"
    assert process_line("10  2 10") == "ERR"

def main():
    out_lines = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.endswith('\r'):
            line = line[:-1]
        out_lines.append(process_line(line))
    sys.stdout.write("\n".join(out_lines))
    if out_lines:
        sys.stdout.write("\n")

if __name__ == "__main__":
    main()
