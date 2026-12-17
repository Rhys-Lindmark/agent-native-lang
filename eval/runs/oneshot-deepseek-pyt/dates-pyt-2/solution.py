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
    if len(s) != 10:
        return None
    if s[4] != '-' or s[7] != '-':
        return None
    ypart, mpart, dpart = s[0:4], s[5:7], s[8:10]
    if not (ypart.isdigit() and mpart.isdigit() and dpart.isdigit()):
        return None
    y, m, d = int(ypart), int(mpart), int(dpart)
    if not valid_date(y, m, d):
        return None
    return (y, m, d)

def days_from_civil(y, m, d):
    y1 = y - 1
    days = y1 * 365 + y1 // 4 - y1 // 100 + y1 // 400
    for mm in range(1, m):
        days += days_in_month(y, mm)
    return days + d - 1

def civil_from_days(z):
    lo, hi = 1, 10000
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
    return (y, m, rem + 1)

def format_date(y, m, d):
    return f"{y:04d}-{m:02d}-{d:02d}"

def in_range_days(days):
    return 0 <= days <= days_from_civil(9999, 12, 31)

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

def weekday_name(y, m, d):
    idx = days_from_civil(y, m, d) % 7
    return WEEKDAYS[idx]

def add_days(y, m, d, n):
    total = days_from_civil(y, m, d) + n
    if not in_range_days(total):
        return None
    return civil_from_days(total)

def diff_days(y1, m1, d1, y2, m2, d2):
    return days_from_civil(y1, m1, d1) - days_from_civil(y2, m2, d2)

def process_line(line):
    line = line.rstrip('\n')
    if line.strip() == '':
        return None
    parts = line.split(' ')
    if any(p == '' for p in parts):
        return "ERR"
    if len(parts) == 3 and parts[1] == '+':
        d = parse_date(parts[0])
        if d is None:
            return "ERR"
        try:
            n = int(parts[2])
        except ValueError:
            return "ERR"
        res = add_days(d[0], d[1], d[2], n)
        if res is None:
            return "ERR"
        return format_date(*res)
    elif len(parts) == 3 and parts[1] == '-':
        d1 = parse_date(parts[0])
        d2 = parse_date(parts[2])
        if d1 is None or d2 is None:
            return "ERR"
        return str(diff_days(d1[0], d1[1], d1[2], d2[0], d2[1], d2[2]))
    elif len(parts) == 2 and parts[0] == 'weekday':
        d = parse_date(parts[1])
        if d is None:
            return "ERR"
        return weekday_name(*d)
    else:
        return "ERR"

def selftest():
    assert is_leap(2000) is True
    assert is_leap(1900) is False
    assert is_leap(2024) is True
    assert is_leap(2023) is False
    assert is_leap(4) is True
    assert is_leap(1) is False

    assert days_in_month(2024, 2) == 29
    assert days_in_month(2023, 2) == 28
    assert days_in_month(2024, 4) == 30
    assert days_in_month(2024, 1) == 31

    assert valid_date(2023, 2, 29) is False
    assert valid_date(2024, 2, 29) is True
    assert valid_date(0, 1, 1) is False
    assert valid_date(10000, 1, 1) is False
    assert valid_date(2024, 13, 1) is False
    assert valid_date(2024, 0, 1) is False
    assert valid_date(2024, 4, 31) is False
    assert valid_date(1, 1, 1) is True
    assert valid_date(9999, 12, 31) is True

    assert parse_date("2024-02-29") == (2024, 2, 29)
    assert parse_date("2023-02-29") is None
    assert parse_date("2024-2-29") is None
    assert parse_date("2024-02-29 ") is None
    assert parse_date("abcd-ef-gh") is None
    assert parse_date("0001-01-01") == (1, 1, 1)
    assert parse_date("9999-12-31") == (9999, 12, 31)

    for date in [(1,1,1), (1,1,2), (2024,2,29), (2000,3,1), (1900,3,1), (9999,12,31), (2023,3,1)]:
        z = days_from_civil(*date)
        assert civil_from_days(z) == date, (date, z, civil_from_days(z))

    assert days_from_civil(1,1,1) == 0
    assert days_from_civil(1,1,2) == 1
    assert days_from_civil(2,1,1) == 365
    assert days_from_civil(2024,3,1) - days_from_civil(2023,3,1) == 366
    assert days_from_civil(2023,3,1) - days_from_civil(2024,3,1) == -366

    assert add_days(2024,2,28,2) == (2024,3,1)
    assert add_days(2024,2,28,1) == (2024,2,29)
    assert add_days(2023,2,28,1) == (2023,3,1)
    assert add_days(2024,3,1,-1) == (2024,2,29)
    assert add_days(1,1,1,-1) is None
    assert add_days(9999,12,31,1) is None
    assert add_days(9999,12,31,0) == (9999,12,31)
    assert add_days(1,1,1,0) == (1,1,1)
    assert add_days(2024,1,1,-1) == (2023,12,31)

    assert weekday_name(1,1,1) == "Monday"
    assert weekday_name(2024,1,1) == "Monday"
    assert weekday_name(2024,1,7) == "Sunday"

    assert process_line("2024-02-28 + 2") == "2024-03-01"
    assert process_line("2024-03-01 - 2023-03-01") == "366"
    assert process_line("weekday 2024-01-01") == "Monday"
    assert process_line("2023-02-29 + 1") == "ERR"
    assert process_line("") is None
    assert process_line("   ") == "ERR"
    assert process_line("2024-01-01  + 1") == "ERR"
    assert process_line("2024-01-01 + 1 ") == "ERR"
    assert process_line("2024-01-01 + x") == "ERR"
    assert process_line("2024-01-01 + 1 + 2") == "ERR"
    assert process_line("weekday 2024-13-01") == "ERR"
    assert process_line("2024-01-01 - 2024-01-01") == "0"
    assert process_line("0001-01-01 - 1") == "ERR"
    assert process_line("9999-12-31 + 1") == "ERR"
    assert process_line("weekday 0001-01-01") == "Monday"

if __name__ == "__main__":
    selftest()
    out = []
    for line in sys.stdin:
        r = process_line(line)
        if r is not None:
            out.append(r)
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")
