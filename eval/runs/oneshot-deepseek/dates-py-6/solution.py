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

def to_ordinal(y, m, d):
    # days since 0001-01-01 (0-based)
    days = 0
    # count full years
    y0 = y - 1
    days += y0 * 365 + y0 // 4 - y0 // 100 + y0 // 400
    for mm in range(1, m):
        days += days_in_month(y, mm)
    days += d - 1
    return days

def from_ordinal(n):
    # find year
    y = 1
    # estimate
    y = n // 365 + 1
    # adjust
    while True:
        start = to_ordinal(y, 1, 1)
        if start > n:
            y -= 1
            start = to_ordinal(y, 1, 1)
        next_start = to_ordinal(y + 1, 1, 1)
        if next_start <= n:
            y += 1
        else:
            break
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
    # 0001-01-01 is Monday
    n = to_ordinal(y, m, d)
    return WEEKDAYS[n % 7]

def process(line):
    tokens = line.split(' ')
    if len(tokens) == 3:
        a, op, b = tokens
        if op == '+':
            da = parse_date(a)
            if da is None:
                return "ERR"
            try:
                n = int(b)
            except ValueError:
                return "ERR"
            # check b format: allow optional sign and digits only
            if b != str(n):
                return "ERR"
            res = to_ordinal(*da) + n
            if res < 0 or res > to_ordinal(9999, 12, 31):
                return "ERR"
            return format_date(*from_ordinal(res))
        elif op == '-':
            da = parse_date(a)
            db = parse_date(b)
            if da is None or db is None:
                return "ERR"
            return str(to_ordinal(*da) - to_ordinal(*db))
        else:
            return "ERR"
    elif len(tokens) == 2:
        if tokens[0] == "weekday":
            d = parse_date(tokens[1])
            if d is None:
                return "ERR"
            return weekday_name(*d)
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

if __name__ == "__main__":
    main()
