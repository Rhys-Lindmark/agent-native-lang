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
    if y < 1 or y > 9999 or m < 1 or m > 12 or d < 1:
        return False
    return d <= days_in_month(y, m)

def days_from_civil(y, m, d):
    # days since 0001-01-01 (which is day 0)
    yy = y - 1
    total = yy * 365 + yy // 4 - yy // 100 + yy // 400
    for mm in range(1, m):
        total += days_in_month(y, mm)
    total += d - 1
    return total

def civil_from_days(z):
    # inverse of days_from_civil
    if z < 0:
        return None
    # binary search
    lo, hi = 1, 10000
    # find year
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if days_from_civil(mid, 1, 1) <= z:
            lo = mid
        else:
            hi = mid - 1
    y = lo
    rem = z - days_from_civil(y, 1, 1)
    m = 1
    while True:
        dim = days_in_month(y, m)
        if rem < dim:
            break
        rem -= dim
        m += 1
    d = rem + 1
    return (y, m, d)

def parse_date(s):
    if len(s) != 10 or s[4] != '-' or s[7] != '-':
        return None
    if not (s[0:4].isdigit() and s[5:7].isdigit() and s[8:10].isdigit()):
        return None
    y = int(s[0:4]); m = int(s[5:7]); d = int(s[8:10])
    if not valid_date(y, m, d):
        return None
    return (y, m, d)

def fmt_date(y, m, d):
    return f"{y:04d}-{m:02d}-{d:02d}"

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

def process(line):
    tokens = line.split(' ')
    if len(tokens) == 3 and tokens[1] == '+':
        dt = parse_date(tokens[0])
        if dt is None:
            return "ERR"
        try:
            n = int(tokens[2])
        except ValueError:
            return "ERR"
        # check token format for integer
        if not (tokens[2].lstrip('-').isdigit() and (tokens[2][0] != '+')):
            return "ERR"
        if tokens[2].startswith('+') or tokens[2].startswith('-') and len(tokens[2]) == 1:
            return "ERR"
        z = days_from_civil(*dt) + n
        res = civil_from_days(z)
        if res is None or res[0] < 1 or res[0] > 9999:
            return "ERR"
        return fmt_date(*res)
    elif len(tokens) == 3 and tokens[1] == '-':
        d1 = parse_date(tokens[0])
        d2 = parse_date(tokens[2])
        if d1 is None or d2 is None:
            return "ERR"
        return str(days_from_civil(*d1) - days_from_civil(*d2))
    elif len(tokens) == 2 and tokens[0] == 'weekday':
        dt = parse_date(tokens[1])
        if dt is None:
            return "ERR"
        z = days_from_civil(*dt)
        # 0001-01-01 is Monday
        return WEEKDAYS[z % 7]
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
