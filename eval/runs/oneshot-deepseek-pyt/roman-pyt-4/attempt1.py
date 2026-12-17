import sys

VAL = {
    'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000
}

PAIRS = [
    (1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'),
    (100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'),
    (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')
]


def to_roman(n):
    if not (1 <= n <= 3999):
        return None
    out = []
    for v, s in PAIRS:
        while n >= v:
            out.append(s)
            n -= v
    return ''.join(out)


def from_roman(s):
    if not s:
        return None
    # must be canonical: compare to to_roman of its parsed value
    total = 0
    i = 0
    L = len(s)
    # parse using subtractive logic
    prev = 0
    for ch in reversed(s):
        if ch not in VAL:
            return None
        v = VAL[ch]
        if v < prev:
            total -= v
        else:
            total += v
            prev = v
    if not (1 <= total <= 3999):
        return None
    if to_roman(total) != s:
        return None
    return total


def is_valid_decimal(tok):
    if not tok:
        return False
    if not tok.isdigit():
        return False
    if len(tok) > 1 and tok[0] == '0':
        return False
    # no sign, no leading zero handled
    return True


def process_line(line):
    parts = line.split(' ')
    if any(p == '' for p in parts):
        return 'ERR'
    cmd = parts[0]
    if cmd == 'toroman':
        if len(parts) != 2:
            return 'ERR'
        ntok = parts[1]
        if not is_valid_decimal(ntok):
            return 'ERR'
        n = int(ntok)
        r = to_roman(n)
        return r if r is not None else 'ERR'
    elif cmd == 'fromroman':
        if len(parts) != 2:
            return 'ERR'
        v = from_roman(parts[1])
        return str(v) if v is not None else 'ERR'
    elif cmd == 'add':
        if len(parts) != 3:
            return 'ERR'
        a = from_roman(parts[1])
        b = from_roman(parts[2])
        if a is None or b is None:
            return 'ERR'
        s = a + b
        r = to_roman(s)
        return r if r is not None else 'ERR'
    else:
        return 'ERR'


def selftest():
    # toroman basics
    assert to_roman(1) == 'I'
    assert to_roman(4) == 'IV'
    assert to_roman(9) == 'IX'
    assert to_roman(40) == 'XL'
    assert to_roman(90) == 'XC'
    assert to_roman(400) == 'CD'
    assert to_roman(900) == 'CM'
    assert to_roman(1994) == 'MCMXCIV'
    assert to_roman(3999) == 'MMMCMXCIX'
    assert to_roman(0) is None
    assert to_roman(4000) is None
    # fromroman valid
    assert from_roman('XIV') == 14
    assert from_roman('MCMXCIV') == 1994
    assert from_roman('I') == 1
    assert from_roman('MMMCMXCIX') == 3999
    # fromroman invalid
    assert from_roman('IIII') is None
    assert from_roman('IC') is None
    assert from_roman('VX') is None
    assert from_roman('MMMM') is None
    assert from_roman('xiv') is None
    assert from_roman('') is None
    # process_line examples
    assert process_line('toroman 1994') == 'MCMXCIV'
    assert process_line('fromroman XIV') == '14'
    assert process_line('fromroman IIII') == 'ERR'
    assert process_line('add X V') == 'XV'
    # add edge: result out of range
    assert process_line('add MMMCMXCIX I') == 'ERR'
    # add with invalid operand
    assert process_line('add X IIII') == 'ERR'
    # other command
    assert process_line('foo 1') == 'ERR'
    # leading zero
    assert process_line('toroman 01994') == 'ERR'
    # single space separation: double space invalid
    assert process_line('toroman  1994') == 'ERR'
    # add overflow lower bound impossible (sums positive), check add works
    assert process_line('add I I') == 'II'
    assert process_line('add CM XC') == 'CMXC'


def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    out = []
    for line in lines:
        if line.strip() == '':
            continue
        out.append(process_line(line))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == '__main__':
    selftest()
    main()
