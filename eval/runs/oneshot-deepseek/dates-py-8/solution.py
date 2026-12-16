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
    if not (1 <= y <= 9999 and 1 <= m <= 12 and 1 <= d <= days_in_month(y, m)):
        return False
    return True

def parse_date(s):
    # exactly YYYY-MM-DD
    if len(s) != 10 or s[4] != '-' or s[7] != '-':
        return None
    y, m, d = s[0:4], s[5:7], s[8:10]
    if not (y.isdigit() and m.isdigit() and d.isdigit()):
        return None
    yi, mi, di = int(y), int(m), int(d)
    if not valid_date(yi, mi, di):
        return None
    return (yi, mi, di)

def days_from_civil(y, m, d):
    # days since 0000-03-01-ish; use a standard algorithm
    # Howard Hinnant's algorithm, epoch 1970-01-01
    yy = y - (1 if m <= 2 else 0)
    era = (yy if yy >= 0 else yy - 399) // 400
    yoe = yy - era * 400
    doy = (153 * (m + (-3 if m > 2 else 9)) + 2) // 5 + d - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    return era * 146097 + doe - 719468

def civil_from_days(z):
    z += 719468
    era = (z if z >= 0 else z - 146096) // 146097
    doe = z - era * 146097
    yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365
    y = yoe + era * 400
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    d = doy - (153 * mp + 2) // 5 + 1
    m = mp + (3 if mp < 10 else -9)
    y += 1 if m <= 2 else 0
    return (y, m, d)

def format_date(t):
    return f"{t[0]:04d}-{t[1]:02d}-{t[2]:02d}"

def in_range(t):
    return 1 <= t[0] <= 9999

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

def weekday_name(t):
    # 1970-01-01 was Thursday
    z = days_from_civil(*t)
    # days since 1970-01-01 -> 0 = Thursday
    idx = (z + 3) % 7  # z=0 -> 3 -> Thursday index (Monday=0)
    return WEEKDAYS[idx]

def process(line):
    parts = line.split(' ')
    if len(parts) == 3 and parts[1] == '+':
        d = parse_date(parts[0])
        if d is None:
            return "ERR"
        nstr = parts[2]
        # integer, optional leading -
        if nstr == '' or nstr == '-' or nstr == '+':
            return "ERR"
        body = nstr[1:] if nstr[0] in '+-' else nstr
        if not body.isdigit():
            return "ERR"
        n = int(nstr)
        z = days_from_civil(*d) + n
        try:
            r = civil_from_days(z)
        except Exception:
            return "ERR"
        if not in_range(r):
            return "ERR"
        return format_date(r)
    elif len(parts) == 3 and parts[1] == '-':
        d1 = parse_date(parts[0])
        d2 = parse_date(parts[2])
        if d1 is None or d2 is None:
            return "ERR"
        diff = days_from_civil(*d1) - days_from_civil(*d2)
        return str(diff)
    elif len(parts) == 2 and parts[0] == 'weekday':
        d = parse_date(parts[1])
        if d is None:
            return "ERR"
        return weekday_name(d)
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
