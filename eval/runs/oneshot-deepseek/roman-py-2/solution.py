import sys

def int_to_roman(n):
    if not (1 <= n <= 3999):
        return None
    vals = [(1000,'M'),(900,'CM'),(500,'D'),(400,'CD'),
            (100,'C'),(90,'XC'),(50,'L'),(40,'XL'),
            (10,'X'),(9,'IX'),(5,'V'),(4,'IV'),(1,'I')]
    out = []
    for v, s in vals:
        while n >= v:
            out.append(s)
            n -= v
    return ''.join(out)

def roman_to_int(s):
    if not s or not s.isupper():
        return None
    vals = {'I':1,'V':5,'X':10,'L':50,'C':100,'D':500,'M':1000}
    for ch in s:
        if ch not in vals:
            return None
    total = 0
    i = 0
    n = len(s)
    while i < n:
        if i+1 < n and vals[s[i]] < vals[s[i+1]]:
            total += vals[s[i+1]] - vals[s[i]]
            i += 2
        else:
            total += vals[s[i]]
            i += 1
    if not (1 <= total <= 3999):
        return None
    if int_to_roman(total) != s:
        return None
    return total

def valid_decimal(tok):
    if not tok or not tok.isdigit():
        return None
    if len(tok) > 1 and tok[0] == '0':
        return None
    return int(tok)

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
        if cmd == 'toroman':
            if len(parts) != 2:
                out.append('ERR')
                continue
            n = valid_decimal(parts[1])
            if n is None:
                out.append('ERR')
                continue
            r = int_to_roman(n)
            out.append(r if r is not None else 'ERR')
        elif cmd == 'fromroman':
            if len(parts) != 2:
                out.append('ERR')
                continue
            v = roman_to_int(parts[1])
            out.append(str(v) if v is not None else 'ERR')
        elif cmd == 'add':
            if len(parts) != 3:
                out.append('ERR')
                continue
            a = roman_to_int(parts[1])
            b = roman_to_int(parts[2])
            if a is None or b is None:
                out.append('ERR')
                continue
            total = a + b
            r = int_to_roman(total)
            out.append(r if r is not None else 'ERR')
        else:
            out.append('ERR')
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')

if __name__ == '__main__':
    main()
