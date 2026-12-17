import sys

def parse_base(s):
    if not s:
        return None
    if len(s) > 1 and s[0] == '0':
        return None
    for c in s:
        if c < '0' or c > '9':
            return None
    val = int(s)
    if val < 2 or val > 36:
        return None
    return val

def digit_value(c):
    if '0' <= c <= '9':
        return ord(c) - ord('0')
    if 'a' <= c <= 'z':
        return ord(c) - ord('a') + 10
    if 'A' <= c <= 'Z':
        return ord(c) - ord('A') + 10
    return -1

def to_base(value, base):
    if value == 0:
        return "0"
    digits = "0123456789abcdefghijklmnopqrstuvwxyz"
    out = []
    while value > 0:
        out.append(digits[value % base])
        value //= base
    return ''.join(reversed(out))

def main():
    LIMIT = 1 << 64
    for line in sys.stdin:
        line = line.rstrip('\n')
        parts = line.split(' ')
        if len(parts) != 3 or any(p == '' for p in parts):
            print("ERR")
            continue
        F_s, T_s, D = parts
        F = parse_base(F_s)
        T = parse_base(T_s)
        if F is None or T is None:
            print("ERR")
            continue
        # validate D
        if not D:
            print("ERR")
            continue
        value = 0
        valid = True
        for c in D:
            dv = digit_value(c)
            if dv < 0 or dv >= F:
                valid = False
                break
            value = value * F + dv
        if not valid:
            print("ERR")
            continue
        if value >= LIMIT:
            print("OVERFLOW")
            continue
        print(to_base(value, T))

if __name__ == "__main__":
    main()
