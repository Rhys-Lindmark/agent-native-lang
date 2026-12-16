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
    yp, mp, dp = s[0:4], s[5:7], s[8:10]
    if not (yp.isdigit() and mp.isdigit() and dp.isdigit()):
        return None
    y, m, d = int(yp), int(mp), int(dp)
    if not valid_date(y, m, d):
        return None
    return (y, m, d)

def to_ordinal(y, m, d):
    # days since 0001-01-01, 0-based
    total = 0
    # years before y
    yy = y - 1
    total += yy * 365 + yy // 4 - yy // 100 + yy // 400
    for mm in range(1, m):
        total += days_in_month(y, mm)
    total += d - 1
    return total

def from_ordinal(n):
    # n is 0-based days since 0001-01-01; must be in valid range
    if n < 0 or n > to_ordinal(9999, 12, 31):
        return None
    # find year
    # approximate
    y = 1
    # binary search for year
    lo, hi = 1, 9999
    while lo < hi:
        mid = (lo + hi + 1) // 2
        start = to_ordinal(mid, 1, 1)
        if start <= n:
            lo = mid
        else:
            hi = mid - 1
    y = lo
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

def parse_int(s):
    # integer with optional sign, digits only
    if s == "":
        return None
    if s[0] in "+-":
        if len(s) == 1:
            return None
        if not s[1:].isdigit():
            return None
    else:
        if not s.isdigit():
            return None
    return int(s)

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == "":
            continue
        # tokens separated by single spaces
        # must be exactly single spaces
        # check: no leading/trailing spaces? The task says tokens separated by single spaces.
        # We'll be strict: no leading/trailing whitespace, exactly single spaces between tokens.
        if line != line.strip():
            out.append("ERR")
            continue
        parts = line.split(' ')
        # check no empty tokens (double spaces)
        if any(p == "" for p in parts):
            out.append("ERR")
            continue

        if len(parts) == 3 and parts[1] == '+':
            d = parse_date(parts[0])
            n = parse_int(parts[2])
            if d is None or n is None:
                out.append("ERR")
                continue
            o = to_ordinal(*d)
            no = o + n
            res = from_ordinal(no)
            if res is None:
                out.append("ERR")
            else:
                out.append(format_date(*res))
        elif len(parts) == 3 and parts[1] == '-':
            # could be date - date
            d1 = parse_date(parts[0])
            d2 = parse_date(parts[2])
            if d1 is None or d2 is None:
                out.append("ERR")
                continue
            diff = to_ordinal(*d1) - to_ordinal(*d2)
            out.append(str(diff))
        elif len(parts) == 2 and parts[0] == 'weekday':
            d = parse_date(parts[1])
            if d is None:
                out.append("ERR")
                continue
            o = to_ordinal(*d)
            # 0001-01-01 is Monday
            wd = o % 7
            out.append(WEEKDAYS[wd])
        else:
            out.append("ERR")
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))

if __name__ == "__main__":
    main()
