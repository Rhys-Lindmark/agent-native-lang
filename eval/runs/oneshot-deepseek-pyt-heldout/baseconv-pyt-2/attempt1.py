import sys

def parse_base(tok):
    """Return base integer if tok is a valid base spec (2..36, no sign, no leading zeros), else None."""
    if not tok:
        return None
    # no sign
    if tok[0] in '+-':
        return None
    # all digits
    for ch in tok:
        if ch < '0' or ch > '9':
            return None
    # no leading zeros unless the token is exactly "0"
    if len(tok) > 1 and tok[0] == '0':
        return None
    val = int(tok)
    if val < 2 or val > 36:
        return None
    return val

def digit_value(ch):
    """Return value of a digit character in [0,35], or -1 if invalid."""
    if '0' <= ch <= '9':
        return ord(ch) - ord('0')
    if 'a' <= ch <= 'z':
        return ord(ch) - ord('a') + 10
    if 'A' <= ch <= 'Z':
        return ord(ch) - ord('A') + 10
    return -1

def parse_digits(dstr, base):
    """Parse dstr in given base. Return (value, ok). ok=False if any invalid digit."""
    if not dstr:
        return 0, False
    val = 0
    for ch in dstr:
        dv = digit_value(ch)
        if dv < 0 or dv >= base:
            return 0, False
        val = val * base + dv
    return val, True

def to_base(value, base):
    """Convert non-negative value to string in base, lowercase, no leading zeros (zero -> '0')."""
    if value == 0:
        return '0'
    digits = []
    while value > 0:
        r = value % base
        if r < 10:
            digits.append(chr(ord('0') + r))
        else:
            digits.append(chr(ord('a') + r - 10))
        value //= base
    digits.reverse()
    return ''.join(digits)

def process_line(line):
    tokens = line.split(' ')
    # Exactly three tokens, and no empty tokens (split on single spaces means empty token possible)
    if len(tokens) != 3:
        return 'ERR'
    # Also reject if any token is empty (double space or leading/trailing space)
    if any(t == '' for t in tokens):
        return 'ERR'
    f_tok, t_tok, d_tok = tokens
    f = parse_base(f_tok)
    if f is None:
        return 'ERR'
    t = parse_base(t_tok)
    if t is None:
        return 'ERR'
    # Check D
    val, ok = parse_digits(d_tok, f)
    if not ok:
        return 'ERR'
    if val >= (1 << 64):
        return 'OVERFLOW'
    return to_base(val, t)

def selftest():
    # Rule: valid base conversion
    assert process_line('10 2 10') == '1010'
    assert process_line('16 10 Ff') == '255'
    # Rule: overflow
    assert process_line('10 16 18446744073709551616') == 'OVERFLOW'
    # Rule: invalid digit for base
    assert process_line('2 10 102') == 'ERR'
    # Rule: F/T validation: out of range
    assert process_line('1 10 0') == 'ERR'
    assert process_line('37 10 0') == 'ERR'
    assert process_line('10 1 0') == 'ERR'
    assert process_line('10 37 0') == 'ERR'
    # Rule: F/T no sign
    assert process_line('+10 2 10') == 'ERR'
    assert process_line('10 -2 10') == 'ERR'
    # Rule: F/T no leading zeros
    assert process_line('010 2 10') == 'ERR'
    assert process_line('10 02 10') == 'ERR'
    # Rule: F/T must be digits only
    assert process_line('1A 2 10') == 'ERR'
    # Rule: D leading zeros allowed
    assert process_line('10 2 00010') == '1010'
    # Rule: case-insensitive digits
    assert process_line('16 10 ff') == '255'
    assert process_line('16 10 FF') == '255'
    # Rule: zero prints 0
    assert process_line('10 2 0') == '0'
    assert process_line('2 10 000') == '0'
    # Rule: exactly three tokens
    assert process_line('10 2') == 'ERR'
    assert process_line('10 2 10 extra') == 'ERR'
    assert process_line('') == 'ERR'
    # Rule: check F/T before D
    assert process_line('1 2 2') == 'ERR'
    assert process_line('2 1 2') == 'ERR'
    # Rule: invalid digit of D takes precedence over overflow
    assert process_line('2 10 11111111111111111111111111111111111111111111111111111111111111112') == 'ERR'
    # Rule: overflow boundary: 2^64 - 1 is fine, 2^64 overflows
    assert process_line('10 10 18446744073709551615') == '18446744073709551615'
    assert process_line('10 10 18446744073709551616') == 'OVERFLOW'
    # Rule: output lowercase
    assert process_line('10 16 255') == 'ff'
    # Rule: base 36
    assert process_line('10 36 35') == 'z'
    assert process_line('36 10 z') == '35'
    # Rule: D empty not possible via three tokens but check parser directly
    v, ok = parse_digits('', 10)
    assert not ok

def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        out.append(process_line(line))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')

if __name__ == "__main__":
    selftest()
    main()
