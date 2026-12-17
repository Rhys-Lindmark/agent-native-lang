import sys

DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"

def parse_base(tok):
    # must be decimal integer 2..36, no sign, no leading zeros
    if not tok.isdigit():
        return None
    # no leading zeros means: either single "0"? but 0 not allowed since must be >=2
    if len(tok) > 1 and tok[0] == '0':
        return None
    val = int(tok)
    if val < 2 or val > 36:
        return None
    return val

def parse_digits(tok, base):
    if len(tok) == 0:
        return None
    value = 0
    limit = 1 << 64
    for ch in tok:
        if '0' <= ch <= '9':
            d = ord(ch) - ord('0')
        elif 'a' <= ch <= 'z':
            d = ord(ch) - ord('a') + 10
        elif 'A' <= ch <= 'Z':
            d = ord(ch) - ord('A') + 10
        else:
            return None
        if d >= base:
            return None
        value = value * base + d
        if value >= limit:
            # keep scanning for invalid digits? We must validate all digits first.
            # But we can't stop early; continue scanning to check validity.
            pass
    # Need to know if value >= limit; recompute? We can recompute safely.
    return value

def convert(value, target):
    if value == 0:
        return "0"
    out = []
    while value > 0:
        out.append(DIGITS[value % target])
        value //= target
    return ''.join(reversed(out))

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    # handle trailing newline: split gives possibly last empty string; ignore only if input ended with newline
    if lines and lines[-1] == '':
        lines = lines[:-1]
    results = []
    for line in lines:
        tokens = line.split(' ')
        if len(tokens) != 3:
            results.append("ERR")
            continue
        f_tok, t_tok, d_tok = tokens
        F = parse_base(f_tok)
        if F is None:
            results.append("ERR")
            continue
        T = parse_base(t_tok)
        if T is None:
            results.append("ERR")
            continue
        # validate digits and compute value, checking overflow
        value = 0
        limit = 1 << 64
        overflow = False
        valid = True
        for ch in d_tok:
            if '0' <= ch <= '9':
                d = ord(ch) - ord('0')
            elif 'a' <= ch <= 'z':
                d = ord(ch) - ord('a') + 10
            elif 'A' <= ch <= 'Z':
                d = ord(ch) - ord('A') + 10
            else:
                valid = False
                break
            if d >= F:
                valid = False
                break
            value = value * F + d
            if value >= limit:
                overflow = True
                # continue scanning to check remaining digits validity
        if not valid:
            results.append("ERR")
            continue
        if overflow:
            results.append("OVERFLOW")
            continue
        results.append(convert(value, T))
    sys.stdout.write('\n'.join(results) + ('\n' if results else ''))
    sys.exit(0)

if __name__ == "__main__":
    main()
