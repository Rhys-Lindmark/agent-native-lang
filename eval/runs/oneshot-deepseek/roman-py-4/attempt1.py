import sys

def to_roman(n):
    if not (1 <= n <= 3999):
        return None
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

def from_roman(s):
    if not s or any(c not in "IVXLCDM" for c in s):
        return None
    vals = {'I':1,'V':5,'X':10,'L':50,'C':100,'D':500,'M':1000}
    total = 0
    prev = 0
    for c in reversed(s):
        v = vals[c]
        if v < prev:
            total -= v
        else:
            total += v
            prev = v
    if not (1 <= total <= 3999):
        return None
    # canonical check
    if to_roman(total) != s:
        return None
    return total

def is_valid_number(s):
    if not s or not s.isdigit():
        return False
    if s[0] == '0':
        return False
    return True

def process(line):
    tokens = line.split(' ')
    if not tokens or tokens[0] == '':
        return None
    cmd = tokens[0]
    if cmd == 'toroman':
        if len(tokens) != 2:
            return "ERR"
        arg = tokens[1]
        if not is_valid_number(arg):
            return "ERR"
        n = int(arg)
        r = to_roman(n)
        return r if r is not None else "ERR"
    elif cmd == 'fromroman':
        if len(tokens) != 2:
            return "ERR"
        v = from_roman(tokens[1])
        return str(v) if v is not None else "ERR"
    elif cmd == 'add':
        if len(tokens) != 3:
            return "ERR"
        a = from_roman(tokens[1])
        b = from_roman(tokens[2])
        if a is None or b is None:
            return "ERR"
        total = a + b
        r = to_roman(total)
        return r if r is not None else "ERR"
    else:
        return "ERR"

def main():
    out_lines = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        res = process(line)
        if res is not None:
            out_lines.append(res)
    sys.stdout.write('\n'.join(out_lines))
    if out_lines:
        sys.stdout.write('\n')

if __name__ == '__main__':
    main()
