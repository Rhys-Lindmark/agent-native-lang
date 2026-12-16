import sys

def is_leap(y):
    return (y % 4 == 0 and y % 100 != 0) or (y % 400 == 0)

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

def to_days(y, m, d):
    # days since 0001-01-01 (0-based)
    total = 0
    # days for full years before y
    yy = y - 1
    total += yy * 365 + yy // 4 - yy // 100 + yy // 400
    for mm in range(1, m):
        total += days_in_month(y, mm)
    total += d - 1
    return total

def from_days(n):
    # n is 0-based days since 0001-01-01
    # find year
    # estimate
    y = n // 365 + 1
    # adjust
    while True:
        start = to_days(y, 1, 1)
        if start > n:
            y -= 1
        else:
            break
    while True:
        start = to_days(y, 1, 1)
        end = to_days(y + 1, 1, 1)
        if start <= n < end:
            break
        if n < start:
            y -= 1
        else:
            y += 1
    rem = n - to_days(y, 1, 1)
    m = 1
    while rem >= days_in_month(y, m):
        rem -= days_in_month(y, m)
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
    return (y, m, d)

def parse_int(s):
    if not s:
        return None
    if s[0] == '-':
        if len(s) == 1:
            return None
        if not s[1:].isdigit():
            return None
        return -int(s[1:])
    if s.isdigit():
        return int(s)
    return None

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

def format_date(y, m, d):
    return f"{y:04d}-{m:02d}-{d:02d}"

def process(line):
    parts = line.split(' ')
    if any(p == '' for p in parts):
        return "ERR"
    if len(parts) == 3:
        if parts[1] == '+':
            dt = parse_date(parts[0])
            n = parse_int(parts[2])
            if dt is None or n is None:
                return "ERR"
            base = to_days(*dt)
            res = base + n
            if res < 0 or res > to_days(9999, 12, 31):
                return "ERR"
            y, m, d = from_days(res)
            return format_date(y, m, d)
        elif parts[1] == '-':
            d1 = parse_date(parts[0])
            d2 = parse_date(parts[2])
            if d1 is None or d2 is None:
                return "ERR"
            return str(to_days(*d1) - to_days(*d2))
        else:
            return "ERR"
    elif len(parts) == 2:
        if parts[0] == 'weekday':
            dt = parse_date(parts[1])
            if dt is None:
                return "ERR"
            n = to_days(*dt)
            return WEEKDAYS[n % 7]
        else:
            return "ERR"
    else:
        return "ERR"

def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        out.append(process(line))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')

if __name__ == '__main__':
    main()
