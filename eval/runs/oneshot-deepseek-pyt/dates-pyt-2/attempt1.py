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

def parse_date(s):
    # exactly YYYY-MM-DD
    if len(s) != 10 or s[4] != '-' or s[7] != '-':
        return None
    ys, ms, ds = s[0:4], s[5:7], s[8:10]
    if not (ys.isdigit() and ms.isdigit() and ds.isdigit()):
        return None
    y, m, d = int(ys), int(ms), int(ds)
    if not valid_date(y, m, d):
        return None
    return (y, m, d)

def to_ordinal(y, m, d):
    # days since 0001-01-01 (ordinal 0)
    # count days before year y
    yp = y - 1
    days = yp * 365 + yp // 4 - yp // 100 + yp // 400
    for mm in range(1, m):
        days += days_in_month(y, mm)
    days += d - 1
    return days

def from_ordinal(n):
    if n < 0:
        return None
    # binary search year
    lo, hi = 1, 10000
    while lo < hi:
        mid = (lo + hi) // 2
        if to_ordinal(mid, 1, 1) <= n:
            lo = mid + 1
        else:
            hi = mid
    y = lo - 1
    if y < 1:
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

def format_date(t):
    return f"{t[0]:04d}-{t[1]:02d}-{t[2]:02d}"

def weekday_name(y, m, d):
    # 0001-01-01 is Monday
    n = to_ordinal(y, m, d)
    names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    return names[n % 7]

def process_line(line):
    line = line.strip()
    if not line:
        return None
    parts = line.split(' ')
    # tokens separated by single spaces: no empty tokens allowed
    if any(p == '' for p in parts):
        return "ERR"
    if len(parts) == 3:
        a, op, b = parts
        if op == '+':
            dt = parse_date(a)
            if dt is None:
                return "ERR"
            # N integer may be negative
            if not is_int(b):
                return "ERR"
            n = int(b)
            res = to_ordinal(*dt) + n
            if res < 0 or res > to_ordinal(9999, 12, 31):
                return "ERR"
            t = from_ordinal(res)
            if t is None:
                return "ERR"
            return format_date(t)
        elif op == '-':
            d1 = parse_date(a)
            d2 = parse_date(b)
            if d1 is None or d2 is None:
                return "ERR"
            return str(to_ordinal(*d1) - to_ordinal(*d2))
        else:
            return "ERR"
    elif len(parts) == 2:
        if parts[0] == 'weekday':
            dt = parse_date(parts[1])
            if dt is None:
                return "ERR"
            return weekday_name(*dt)
        return "ERR"
    else:
        return "ERR"

def is_int(s):
    if not s:
        return False
    if s[0] in '+-':
        s2 = s[1:]
        return s2.isdigit() and len(s2) > 0
    return s.isdigit()

def selftest():
    # leap year rules
    assert is_leap(2000)
    assert not is_leap(1900)
    assert is_leap(2024)
    assert not is_leap(2023)
    assert is_leap(1600)
    assert not is_leap(1700)
    # days in month
    assert days_in_month(2024, 2) == 29
    assert days_in_month(2023, 2) == 28
    assert days_in_month(2023, 4) == 30
    assert days_in_month(2023, 1) == 31
    # valid date
    assert valid_date(2024, 2, 29)
    assert not valid_date(2023, 2, 29)
    assert not valid_date(2023, 13, 1)
    assert not valid_date(0, 1, 1)
    assert not valid_date(10000, 1, 1)
    # parse date
    assert parse_date("2024-02-29") == (2024, 2, 29)
    assert parse_date("2023-02-29") is None
    assert parse_date("2024-2-29") is None
    assert parse_date("2024-02-29x") is None
    assert parse_date("2024/02/29") is None
    # ordinal roundtrip
    assert to_ordinal(1, 1, 1) == 0
    assert to_ordinal(1, 1, 2) == 1
    assert to_ordinal(1, 2, 1) == 31
    assert to_ordinal(2, 1, 1) == 365
    assert to_ordinal(2024, 1, 1) == 738886
    for t in [(1,1,1), (1,12,31), (4,2,29), (100,1,1), (400,12,31), (2024,2,29), (9999,12,31)]:
        n = to_ordinal(*t)
        assert from_ordinal(n) == t
    # weekday: 0001-01-01 Monday
    assert weekday_name(1, 1, 1) == "Monday"
    assert weekday_name(2024, 1, 1) == "Monday"
    # process examples
    assert process_line("2024-02-28 + 2") == "2024-03-01"
    assert process_line("2024-03-01 - 2023-03-01") == "366"
    assert process_line("weekday 2024-01-01") == "Monday"
    assert process_line("2023-02-29 + 1") == "ERR"
    # edge cases
    assert process_line("9999-12-31 + 1") == "ERR"
    assert process_line("0001-01-01 - 1") == "ERR"
    assert process_line("0001-01-01 - 0001-01-01") == "0"
    assert process_line("0001-01-01 + 0") == "0001-01-01"
    assert process_line("2024-01-01 + -1") == "2023-12-31"
    assert process_line("2024-01-01 - 2024-01-02") == "-1"
    assert process_line("weekday 0001-01-01") == "Monday"
    assert process_line("weekday 2023-02-29") == "ERR"
    assert process_line("2024-01-01  +  1") == "ERR"
    assert process_line("2024-01-01 + 1 ") == "ERR"
    assert process_line("") is None
    assert process_line("   ") is None
    assert process_line("2024-01-01 + x") == "ERR"
    assert process_line("2024-01-01 + 1.5") == "ERR"
    assert process_line("2024-01-01 * 1") == "ERR"
    assert process_line("weekday") == "ERR"
    assert process_line("weekday 2024-01-01 extra") == "ERR"
    # from_ordinal out of range
    assert from_ordinal(-1) is None

def main():
    selftest()
    out = []
    for line in sys.stdin:
        r = process_line(line)
        if r is not None:
            out.append(r)
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")

if __name__ == "__main__":
    main()
