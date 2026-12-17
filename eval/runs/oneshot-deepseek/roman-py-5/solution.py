import sys

def int_to_roman(n):
    vals = [(1000,'M'),(900,'CM'),(500,'D'),(400,'CD'),(100,'C'),
            (90,'XC'),(50,'L'),(40,'XL'),(10,'X'),(9,'IX'),
            (5,'V'),(4,'IV'),(1,'I')]
    out = []
    for v, s in vals:
        while n >= v:
            out.append(s)
            n -= v
    return ''.join(out)

def roman_to_int(s):
    if not s:
        return None
    vals = {'I':1,'V':5,'X':10,'L':50,'C':100,'D':500,'M':1000}
    total = 0
    prev = 0
    for ch in reversed(s):
        if ch not in vals:
            return None
        v = vals[ch]
        if v < prev:
            total -= v
        else:
            total += v
            prev = v
    if total < 1 or total > 3999:
        return None
    if int_to_roman(total) != s:
        return None
    return total

def parse_int(tok):
    if not tok or not tok.isdigit():
        return None
    if len(tok) > 1 and tok[0] == '0':
        return None
    n = int(tok)
    if n < 1 or n > 3999:
        return None
    return n

def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if not line.strip():
            continue
        parts = line.split(' ')
        if any(p == '' for p in parts):
            out.append('ERR')
            continue
        cmd = parts[0]
        if cmd == 'toroman' and len(parts) == 2:
            n = parse_int(parts[1])
            if n is None:
                out.append('ERR')
            else:
                out.append(int_to_roman(n))
        elif cmd == 'fromroman' and len(parts) == 2:
            v = roman_to_int(parts[1])
            if v is None:
                out.append('ERR')
            else:
                out.append(str(v))
        elif cmd == 'add' and len(parts) == 3:
            a = roman_to_int(parts[1])
            b = roman_to_int(parts[2])
            if a is None or b is None:
                out.append('ERR')
            else:
                s = a + b
                if s < 1 or s > 3999:
                    out.append('ERR')
                else:
                    out.append(int_to_roman(s))
        else:
            out.append('ERR')
    sys.stdout.write('\n'.join(out) + ('\n' if out else ''))

if __name__ == '__main__':
    main()
