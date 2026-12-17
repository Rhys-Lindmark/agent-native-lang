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
    if len(s) != 10 or s[4] != '-' or s[7] != '-':
        return None
    if not (s[0:4].isdigit() and s[5:7].isdigit() and s[8:10].isdigit()):
        return None
    y = int(s[0:4]); m = int(s[5:7]); d = int(s[8:10])
    if not valid_date(y, m, d):
        return None
    return (y, m, d)

def to_days(y, m, d):
    # days since 0001-01-01, with 0001-01-01 = 0
    y1 = y - 1
    days = y1 * 365 + y1 // 4 - y1 // 100 + y1 // 400
    for mm in range(1, m):
        days += days_in_month(y, mm)
    days += d - 1
    return days

def from_days(n):
    # n days since 0001-01-01
    if n < 0:
        return None
    # find year
    y = 1
    # binary search year
    lo, hi = 1, 10000
    while lo <= hi:
        mid = (lo + hi) // 2
        start = to_days(mid, 1, 1)
        if start <= n:
            y = mid
            lo = mid + 1
        else:
            hi = mid - 1
    rem = n - to_days(y, 1, 1)
    m = 1
    while True:
        dim = days_in_month(y, m)
        if rem < dim:
            break
        rem -= dim
        m += 1
    d = rem + 1
    if not valid_date(y, m, d):
        return None
    return (y, m, d)

def format_date(y, m, d):
    return f"{y:04d}-{m:02d}-{d:02d}"

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

def weekday_name(y, m, d):
    # 0001-01-01 is Monday
    n = to_days(y, m, d)
    return WEEKDAYS[n % 7]

def process(line):
    line = line.rstrip('\n')
    if line.strip() == '':
        return None
    tokens = line.split(' ')
    # check single spaces: no empty tokens allowed
    if any(t == '' for t in tokens):
        return "ERR"
    if len(tokens) == 3 and tokens[1] == '+':
        d = parse_date(tokens[0])
        if d is None:
            return "ERR"
        try:
            n = int(tokens[2])
        except ValueError:
            return "ERR"
        # reject non-canonical integer like "+5" or "05"? int accepts them. Task says integer; allow.
        base = to_days(*d)
        res = base + n
        if res < 0 or res > to_days(9999, 12, 31):
            return "ERR"
        r = from_days(res)
        if r is None:
            return "ERR"
        return format_date(*r)
    if len(tokens) == 3 and tokens[1] == '-':
        d1 = parse_date(tokens[0])
        d2 = parse_date(tokens[2])
        if d1 is None or d2 is None:
            return "ERR"
        return str(to_days(*d1) - to_days(*d2))
    if len(tokens) == 2 and tokens[0] == 'weekday':
        d = parse_date(tokens[1])
        if d is None:
            return "ERR"
        return weekday_name(*d)
    return "ERR"

def main():
    out = []
    for line in sys.stdin:
        r = process(line)
        if r is not None:
            out.append(r)
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')

if __name__ == '__main__':
    main()
