import sys

def parse_date(s):
    if len(s) != 10:
        return None
    if s[4] != '-' or s[7] != '-':
        return None
    ys, ms, ds = s[0:4], s[5:7], s[8:10]
    for part in (ys, ms, ds):
        if not part.isdigit():
            return None
    y = int(ys); m = int(ms); d = int(ds)
    if y < 1 or y > 9999:
        return None
    if m < 1 or m > 12:
        return None
    if d < 1:
        return None
    if d > days_in_month(y, m):
        return None
    return (y, m, d)

def is_leap(y):
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)

def days_in_month(y, m):
    if m == 2:
        return 29 if is_leap(y) else 28
    if m in (4, 6, 9, 11):
        return 30
    return 31

def days_from_civil(y, m, d):
    # days since 0001-01-01 (which is day 0)
    y -= 1
    era = y // 400
    yoe = y - era * 400
    mp = (m + 9) % 12
    doy = (153 * mp + 2) // 5 + d - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    return era * 146097 + doe

def civil_from_days(z):
    # inverse of days_from_civil
    era = z // 146097
    doe = z - era * 146097
    yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365
    y = yoe + era * 400
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    d = doy - (153 * mp + 2) // 5 + 1
    m = mp + 3 if mp < 10 else mp - 9
    return (y + 1, m, d)

def format_date(y, m, d):
    return f"{y:04d}-{m:02d}-{d:02d}"

MIN_DAYS = days_from_civil(1, 1, 1)
MAX_DAYS = days_from_civil(9999, 12, 31)

def in_range(z):
    return MIN_DAYS <= z <= MAX_DAYS

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

def handle(line):
    tokens = line.split(' ')
    if len(tokens) == 3:
        a, op, b = tokens
        if op == '+':
            d = parse_date(a)
            if d is None:
                return "ERR"
            # b is integer
            if not is_int(b):
                return "ERR"
            n = int(b)
            z = days_from_civil(*d) + n
            if not in_range(z):
                return "ERR"
            return format_date(*civil_from_days(z))
        elif op == '-':
            d1 = parse_date(a)
            d2 = parse_date(b)
            if d1 is None or d2 is None:
                return "ERR"
            return str(days_from_civil(*d1) - days_from_civil(*d2))
        else:
            return "ERR"
    elif len(tokens) == 2:
        if tokens[0] == 'weekday':
            d = parse_date(tokens[1])
            if d is None:
                return "ERR"
            z = days_from_civil(*d)
            # 0001-01-01 is Monday
            return WEEKDAYS[z % 7]
        return "ERR"
    else:
        return "ERR"

def is_int(s):
    if not s:
        return False
    if s[0] in '+-':
        return s[1:].isdigit() and len(s) > 1
    return s.isdigit()

def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        out.append(handle(line))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')

if __name__ == '__main__':
    main()
