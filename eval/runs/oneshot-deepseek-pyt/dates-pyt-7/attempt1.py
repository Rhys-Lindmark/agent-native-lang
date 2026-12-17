import sys

def is_leap(y):
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)

def days_in_month(y, m):
    if m == 2:
        return 29 if is_leap(y) else 28
    if m in (4, 6, 9, 11):
        return 30
    return 31

def valid_date(y, m, d):
    if not (1 <= y <= 9999):
        return False
    if not (1 <= m <= 12):
        return False
    if not (1 <= d <= days_in_month(y, m)):
        return False
    return True

def to_ordinal(y, m, d):
    # days since 0001-01-01, with 0001-01-01 = 0
    total = 0
    # days in years before y
    yp = y - 1
    total += yp * 365 + yp // 4 - yp // 100 + yp // 400
    for mm in range(1, m):
        total += days_in_month(y, mm)
    total += d - 1
    return total

def from_ordinal(n):
    # n = days since 0001-01-01
    # find year
    lo, hi = 1, 9999
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if to_ordinal(mid, 1, 1) <= n:
            lo = mid
        else:
            hi = mid - 1
    y = lo
    rem = n - to_ordinal(y, 1, 1)
    m = 1
    while True:
        dim = days_in_month(y, m)
        if rem < dim:
            break
        rem -= dim
        m += 1
    d = rem + 1
    return y, m, d

def parse_date(s):
    if len(s) != 10:
        return None
    if s[4] != '-' or s[7] != '-':
        return None
    ys, ms, ds = s[0:4], s[5:7], s[8:10]
    if not (ys.isdigit() and ms.isdigit() and ds.isdigit()):
        return None
    y, m, d = int(ys), int(ms), int(ds)
    if not valid_date(y, m, d):
        return None
    return y, m, d

def format_date(y, m, d):
    return f"{y:04d}-{m:02d}-{d:02d}"

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

def weekday_name(y, m, d):
    # 0001-01-01 is Monday
    return WEEKDAYS[to_ordinal(y, m, d) % 7]

def process(line):
    parts = line.split(' ')
    if len(parts) == 4 and parts[1] == '+' and parts[2] == '':
        return None
    # handle forms
    if len(parts) == 4 and parts[1] == '+':
        dstr, op, nstr = parts[0], parts[1], parts[3]
        if parts[2] != '':
            return None
    # re-split properly
    tokens = line.split(' ')
    if len(tokens) == 1 and tokens[0].startswith('weekday'):
        return None
    # weekday
    if tokens[0] == 'weekday':
        if len(tokens) != 2:
            return 'ERR'
        dt = parse_date(tokens[1])
        if dt is None:
            return 'ERR'
        return weekday_name(*dt)
    # D + N
    if len(tokens) == 3 and tokens[1] == '+':
        dt = parse_date(tokens[0])
        if dt is None:
            return 'ERR'
        ns = tokens[2]
        if not is_int(ns):
            return 'ERR'
        n = int(ns)
        base = to_ordinal(*dt)
        res = base + n
        if res < 0 or res > to_ordinal(9999, 12, 31):
            return 'ERR'
        return format_date(*from_ordinal(res))
    # D1 - D2
    if len(tokens) == 3 and tokens[1] == '-':
        d1 = parse_date(tokens[0])
        d2 = parse_date(tokens[2])
        if d1 is None or d2 is None:
            return 'ERR'
        return str(to_ordinal(*d1) - to_ordinal(*d2))
    return 'ERR'

def is_int(s):
    if len(s) == 0:
        return False
    i = 0
    if s[0] in '+-':
        if len(s) == 1:
            return False
        i = 1
    for c in s[i:]:
        if c not in '0123456789':
            return False
    return True

def selftest():
    assert is_leap(2000) == True
    assert is_leap(1900) == False
    assert is_leap(2024) == True
    assert is_leap(2023) == False
    assert days_in_month(2024, 2) == 29
    assert days_in_month(2023, 2) == 28
    assert days_in_month(2023, 4) == 30
    assert days_in_month(2023, 1) == 31
    assert valid_date(2023, 2, 29) == False
    assert valid_date(2024, 2, 29) == True
    assert valid_date(0, 1, 1) == False
    assert valid_date(10000, 1, 1) == False
    assert valid_date(2023, 13, 1) == False
    assert valid_date(2023, 0, 1) == False
    assert valid_date(2023, 1, 0) == False
    assert to_ordinal(1, 1, 1) == 0
    assert to_ordinal(1, 1, 2) == 1
    assert to_ordinal(1, 2, 1) == 31
    assert to_ordinal(2, 1, 1) == 365
    assert to_ordinal(2024, 3, 1) - to_ordinal(2023, 3, 1) == 366
    assert from_ordinal(0) == (1, 1, 1)
    assert from_ordinal(365) == (2, 1, 1)
    assert from_ordinal(to_ordinal(9999, 12, 31)) == (9999, 12, 31)
    assert format_date(1, 1, 1) == "0001-01-01"
    assert format_date(9999, 12, 31) == "9999-12-31"
    assert parse_date("2024-02-29") == (2024, 2, 29)
    assert parse_date("2023-02-29") is None
    assert parse_date("0001-01-01") == (1, 1, 1)
    assert parse_date("9999-12-31") == (9999, 12, 31)
    assert parse_date("0000-01-01") is None
    assert parse_date("10000-01-01") is None
    assert weekday_name(1, 1, 1) == "Monday"
    assert weekday_name(2024, 1, 1) == "Monday"
    assert process("2024-02-28 + 2") == "2024-03-01"
    assert process("2024-03-01 - 2023-03-01") == "366"
    assert process("weekday 2024-01-01") == "Monday"
    assert process("2023-02-29 + 1") == "ERR"
    assert process("2024-01-01 + -1") == "2023-12-31"
    assert process("0001-01-01 + -1") == "ERR"
    assert process("9999-12-31 + 1") == "ERR"
    assert process("2024-01-01 - 2024-01-01") == "0"
    assert process("2024-01-02 - 2024-01-01") == "1"
    assert process("2024-01-01 - 2024-01-02") == "-1"
    assert process("weekday 2024-02-30") == "ERR"
    assert process("garbage") == "ERR"
    assert process("2024-01-01 + x") == "ERR"
    assert process("2024-01-01+1") == "ERR"
    assert process("weekday") == "ERR"
    assert process("2024-01-01 + 1 extra") == "ERR"

def main():
    selftest()
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        out.append(process(line))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')

if __name__ == "__main__":
    main()
