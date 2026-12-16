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

def parse_date(s):
    # exact YYYY-MM-DD
    if len(s) != 10:
        return None
    if s[4] != '-' or s[7] != '-':
        return None
    yp, mp, dp = s[0:4], s[5:7], s[8:10]
    if not (yp.isdigit() and mp.isdigit() and dp.isdigit()):
        return None
    y, m, d = int(yp), int(mp), int(dp)
    if not valid_date(y, m, d):
        return None
    return (y, m, d)

def to_ordinal(y, m, d):
    # days since 0001-01-01 = 1
    # days before year y
    y1 = y - 1
    days = y1 * 365 + y1 // 4 - y1 // 100 + y1 // 400
    for mm in range(1, m):
        days += days_in_month(y, mm)
    days += d
    return days

def from_ordinal(n):
    # n is ordinal (1-based). Return (y,m,d) or None if out of range
    if n < 1:
        return None
    # find year
    # estimate
    y = (n * 400) // 146097 + 1
    while True:
        start = to_ordinal(y, 1, 1)
        if start > n:
            y -= 1
            continue
        end = to_ordinal(y, 12, 31)
        if end < n:
            y += 1
            continue
        break
    if not (1 <= y <= 9999):
        return None
    rem = n - to_ordinal(y, 1, 1)
    m = 1
    while True:
        dim = days_in_month(y, m)
        if rem < dim:
            break
        rem -= dim
        m += 1
    d = rem + 1
    return (y, m, d)

def format_date(y, m, d):
    return f"{y:04d}-{m:02d}-{d:02d}"

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

def weekday_name(y, m, d):
    # 0001-01-01 is Monday (proleptic Gregorian)
    n = to_ordinal(y, m, d)
    return WEEKDAYS[(n - 1) % 7]

def parse_int(s):
    # integer with optional sign, no leading + unless it's the only char? allow standard
    if s == '':
        return None
    if s[0] in '+-':
        if len(s) == 1:
            return None
        body = s[1:]
    else:
        body = s
    if not body.isdigit():
        return None
    return int(s)

def process(line):
    parts = line.split(' ')
    if len(parts) < 1:
        return "ERR"
    # check for empty tokens (double spaces)
    for p in parts:
        if p == '':
            return "ERR"
    if parts[0] == 'weekday':
        if len(parts) != 2:
            return "ERR"
        dt = parse_date(parts[1])
        if dt is None:
            return "ERR"
        return weekday_name(*dt)
    # otherwise first token is a date
    if len(parts) != 3:
        return "ERR"
    d1 = parse_date(parts[0])
    if d1 is None:
        return "ERR"
    op = parts[1]
    if op == '+':
        n = parse_int(parts[2])
        if n is None:
            return "ERR"
        o = to_ordinal(*d1) + n
        res = from_ordinal(o)
        if res is None:
            return "ERR"
        return format_date(*res)
    elif op == '-':
        d2 = parse_date(parts[2])
        if d2 is None:
            return "ERR"
        return str(to_ordinal(*d1) - to_ordinal(*d2))
    else:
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
