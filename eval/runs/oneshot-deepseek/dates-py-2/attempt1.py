import sys

MIN_ORD = 1
MAX_ORD = 3652059  # 9999-12-31

def is_leap(y):
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)

DAYS_IN_MONTH = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

def days_in_month(y, m):
    if m == 2 and is_leap(y):
        return 29
    return DAYS_IN_MONTH[m]

def parse_date(s):
    if len(s) != 10:
        return None
    if s[4] != '-' or s[7] != '-':
        return None
    ys, ms, ds = s[0:4], s[5:7], s[8:10]
    if not (ys.isdigit() and ms.isdigit() and ds.isdigit()):
        return None
    y, m, d = int(ys), int(ms), int(ds)
    if y < 1 or y > 9999:
        return None
    if m < 1 or m > 12:
        return None
    if d < 1 or d > days_in_month(y, m):
        return None
    return (y, m, d)

def to_ord(y, m, d):
    # days since 0001-01-01 (ordinal, 1-based)
    y1 = y - 1
    days = y1 * 365 + y1 // 4 - y1 // 100 + y1 // 400
    for mm in range(1, m):
        days += days_in_month(y, mm)
    days += d
    return days

def from_ord(n):
    # n is 1-based ordinal
    # find year
    y = 1
    # binary search for year
    lo, hi = 1, 9999
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if to_ord(mid, 1, 1) <= n:
            lo = mid
        else:
            hi = mid - 1
    y = lo
    rem = n - to_ord(y, 1, 1) + 1  # day of year, 1-based
    m = 1
    while True:
        dim = days_in_month(y, m)
        if rem <= dim:
            break
        rem -= dim
        m += 1
    d = rem
    return (y, m, d)

def format_date(y, m, d):
    return f"{y:04d}-{m:02d}-{d:02d}"

def parse_int(s):
    if len(s) == 0:
        return None
    if s[0] == '-':
        if len(s) == 1:
            return None
        body = s[1:]
        if not body.isdigit():
            return None
        return -int(body)
    if not s.isdigit():
        return None
    return int(s)

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

def process(line):
    tokens = line.split(' ')
    # tokens separated by single spaces; ensure no empty tokens
    if any(t == '' for t in tokens):
        return "ERR"
    if len(tokens) == 3 and tokens[1] == '+':
        d = parse_date(tokens[0])
        if d is None:
            return "ERR"
        n = parse_int(tokens[2])
        if n is None:
            return "ERR"
        o = to_ord(*d) + n
        if o < MIN_ORD or o > MAX_ORD:
            return "ERR"
        return format_date(*from_ord(o))
    if len(tokens) == 3 and tokens[1] == '-':
        d1 = parse_date(tokens[0])
        d2 = parse_date(tokens[2])
        if d1 is None or d2 is None:
            return "ERR"
        return str(to_ord(*d1) - to_ord(*d2))
    if len(tokens) == 2 and tokens[0] == 'weekday':
        d = parse_date(tokens[1])
        if d is None:
            return "ERR"
        o = to_ord(*d)
        # 0001-01-01 is Monday
        idx = (o - 1) % 7
        return WEEKDAYS[idx]
    return "ERR"

def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        out.append(process(line))
    sys.stdout.write('\n'.join(out) + ('\n' if out else ''))

if __name__ == '__main__':
    main()
