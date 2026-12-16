import sys

def parse_date(s):
    if len(s) != 10 or s[4] != '-' or s[7] != '-':
        return None
    if not (s[0:4].isdigit() and s[5:7].isdigit() and s[8:10].isdigit()):
        return None
    y = int(s[0:4]); m = int(s[5:7]); d = int(s[8:10])
    if y < 1 or y > 9999 or m < 1 or m > 12 or d < 1:
        return None
    if d > days_in_month(y, m):
        return None
    return (y, m, d)

def is_leap(y):
    return (y % 4 == 0 and y % 100 != 0) or (y % 400 == 0)

def days_in_month(y, m):
    if m == 2:
        return 29 if is_leap(y) else 28
    if m in (4, 6, 9, 11):
        return 30
    return 31

def to_ordinal(y, m, d):
    # days since 0001-01-01 (ordinal 1)
    days = 0
    # count days for full years before y
    yy = y - 1
    days += yy * 365 + yy // 4 - yy // 100 + yy // 400
    for mm in range(1, m):
        days += days_in_month(y, mm)
    days += d
    return days

def from_ordinal(n):
    # n is 1-based ordinal
    if n < 1 or n > 3652059:
        return None
    # binary search year
    lo, hi = 1, 10000
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if to_ordinal(mid, 1, 1) <= n:
            lo = mid
        else:
            hi = mid - 1
    y = lo
    rem = n - to_ordinal(y, 1, 1) + 1
    m = 1
    while True:
        dim = days_in_month(y, m)
        if rem <= dim:
            break
        rem -= dim
        m += 1
    return (y, m, rem)

def format_date(t):
    return f"{t[0]:04d}-{t[1]:02d}-{t[2]:02d}"

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        parts = line.split(' ')
        # validate token spacing: single spaces, no leading/trailing
        if line != ' '.join(parts) or '' in parts:
            out.append("ERR")
            continue
        ok = False
        if len(parts) == 3 and parts[1] == '+':
            d = parse_date(parts[0])
            if d is not None and parts[2].lstrip('-').isdigit():
                n = int(parts[2])
                o = to_ordinal(*d) + n
                r = from_ordinal(o)
                if r is not None:
                    out.append(format_date(r))
                    ok = True
        elif len(parts) == 3 and parts[1] == '-':
            d1 = parse_date(parts[0])
            d2 = parse_date(parts[2])
            if d1 is not None and d2 is not None:
                out.append(str(to_ordinal(*d1) - to_ordinal(*d2)))
                ok = True
        elif len(parts) == 2 and parts[0] == 'weekday':
            d = parse_date(parts[1])
            if d is not None:
                o = to_ordinal(*d)
                out.append(WEEKDAYS[(o - 1) % 7])
                ok = True
        if not ok:
            out.append("ERR")
    sys.stdout.write('\n'.join(out) + ('\n' if out else ''))

main()
