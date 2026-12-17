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
    # days since 0001-01-01, where 0001-01-01 = 1
    total = 0
    # full years before y
    y_prev = y - 1
    total += y_prev * 365
    total += y_prev // 4 - y_prev // 100 + y_prev // 400
    # months before m in year y
    for mm in range(1, m):
        total += days_in_month(y, mm)
    total += d
    return total

def from_ordinal(n):
    # n is days since 0001-01-01 with 0001-01-01 = 1
    if n < 1 or n > 3652059:  # 9999-12-31 ordinal
        return None
    # binary search for year
    lo, hi = 1, 9999
    while lo < hi:
        mid = (lo + hi + 1) // 2
        # ordinal of mid-01-01
        if to_ordinal(mid, 1, 1) <= n:
            lo = mid
        else:
            hi = mid - 1
    y = lo
    rem = n - to_ordinal(y, 1, 1) + 1  # day of year, 1-based
    m = 1
    while True:
        dim = days_in_month(y, m)
        if rem <= dim:
            d = rem
            break
        rem -= dim
        m += 1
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

def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        parts = line.split(' ')
        # tokens separated by single spaces
        if any(p == '' for p in parts):
            out.append("ERR")
            continue
        try:
            if len(parts) == 3 and parts[1] == '+':
                dt = parse_date(parts[0])
                if dt is None:
                    out.append("ERR")
                    continue
                ns = parts[2]
                # integer check
                if not (ns.lstrip('-').isdigit() and ns not in ('-', '')):
                    out.append("ERR")
                    continue
                if ns.startswith('-') and ns[1:].isdigit():
                    n = -int(ns[1:])
                elif ns.isdigit():
                    n = int(ns)
                else:
                    out.append("ERR")
                    continue
                y, m, d = dt
                ordinal = to_ordinal(y, m, d) + n
                res = from_ordinal(ordinal)
                if res is None:
                    out.append("ERR")
                else:
                    out.append(format_date(*res))
            elif len(parts) == 3 and parts[1] == '-':
                d1 = parse_date(parts[0])
                d2 = parse_date(parts[2])
                if d1 is None or d2 is None:
                    out.append("ERR")
                    continue
                diff = to_ordinal(*d1) - to_ordinal(*d2)
                out.append(str(diff))
            elif len(parts) == 2 and parts[0] == 'weekday':
                dt = parse_date(parts[1])
                if dt is None:
                    out.append("ERR")
                    continue
                ordinal = to_ordinal(*dt)
                # 0001-01-01 is Monday
                out.append(WEEKDAYS[(ordinal - 1) % 7])
            else:
                out.append("ERR")
        except Exception:
            out.append("ERR")
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')

if __name__ == '__main__':
    main()
