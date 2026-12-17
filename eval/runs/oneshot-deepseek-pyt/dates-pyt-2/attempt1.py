import sys

# ---------- Calendar helpers ----------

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
    """Parse YYYY-MM-DD exactly. Return (y,m,d) or None."""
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
    """Days since 0001-01-01 (day 0). Howard Hinnant's algorithm."""
    y -= 1
    era = y // 400
    yoe = y - era * 400  # [0, 399]
    doy = (153 * (m + (-3 if m > 2 else 9)) + 2) // 5 + d - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    return era * 146097 + doe

def civil_from_days(z):
    """Inverse of days_from_civil. Returns (y,m,d) or None if out of range."""
    z += 0
    era = z // 146097
    doe = z - era * 146097
    yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365
    y = yoe + era * 400
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    d = doy - (153 * mp + 2) // 5 + 1
    m = mp + 3 if mp < 10 else mp - 9
    if m <= 2:
        y += 1
    return (y, m, d)

def format_date(y, m, d):
    return f"{y:04d}-{m:02d}-{d:02d}"

def in_range_days(days):
    return 0 <= days <= days_from_civil(9999, 12, 31)

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

def weekday_name(y, m, d):
    # 0001-01-01 is a Monday.
    idx = days_from_civil(y, m, d) % 7
    return WEEKDAYS[idx]

def add_days(y, m, d, n):
    total = days_from_civil(y, m, d) + n
    if not in_range_days(total):
        return None
    return civil_from_days(total)

def diff_days(y1, m1, d1, y2, m2, d2):
    return days_from_civil(y1, m1, d1) - days_from_civil(y2, m2, d2)

# ---------- Query processing ----------

def process_line(line):
    line = line.rstrip('\n')
    if line.strip() == '':
        return None  # blank lines are skipped (not printed)
    # Tokens separated by single spaces.
    parts = line.split(' ')
    # Reject if any empty token (double spaces) or leading/trailing spaces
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
        # Ensure integer format is valid (no leading + maybe fine; int() handles)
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

# ---------- Self test ----------

def selftest():
    # Leap year rules
    assert is_leap(2000) is True
    assert is_leap(1900) is False
    assert is_leap(2024) is True
    assert is_leap(2023) is False
    assert is_leap(4) is True
    assert is_leap(1) is False

    # days_in_month
    assert days_in_month(2024, 2) == 29
    assert days_in_month(2023, 2) == 28
    assert days_in_month(2024, 4) == 30
    assert days_in_month(2024, 1) == 31

    # valid_date
    assert valid_date(2023, 2, 29) is False
    assert valid_date(2024, 2, 29) is True
    assert valid_date(0, 1, 1) is False
    assert valid_date(10000, 1, 1) is False
    assert valid_date(2024, 13, 1) is False
    assert valid_date(2024, 0, 1) is False
    assert valid_date(2024, 4, 31) is False
    assert valid_date(1, 1, 1) is True
    assert valid_date(9999, 12, 31) is True

    # parse_date
    assert parse_date("2024-02-29") == (2024, 2, 29)
    assert parse_date("2023-02-29") is None
    assert parse_date("2024-2-29") is None
    assert parse_date("2024-02-29 ") is None
    assert parse_date("abcd-ef-gh") is None
    assert parse_date("0001-01-01") == (1, 1, 1)
    assert parse_date("9999-12-31") == (9999, 12, 31)

    # days_from_civil / civil_from_days roundtrip
    for date in [(1,1,1), (1,1,2), (2024,2,29), (2000,3,1), (1900,3,1), (9999,12,31), (2023,3,1)]:
        z = days_from_civil(*date)
        assert civil_from_days(z) == date

    # Known diffs
    assert days_from_civil(1,1,1) == 0
    assert days_from_civil(1,1,2) == 1
    assert days_from_civil(2,1,1) == 365
    assert days_from_civil(2024,3,1) - days_from_civil(2023,3,1) == 366
    assert days_from_civil(2023,3,1) - days_from_civil(2024,3,1) == -366

    # add_days
    assert add_days(2024,2,28,2) == (2024,3,1)
    assert add_days(2024,2,28,1) == (2024,2,29)
    assert add_days(2023,2,28,1) == (2023,3,1)
    assert add_days(2024,3,1,-1) == (2024,2,29)
    assert add_days(1,1,1,-1) is None
    assert add_days(9999,12,31,1) is None
    assert add_days(9999,12,31,0) == (9999,12,31)
    assert add_days(1,1,1,0) == (1,1,1)
    assert add_days(2024,1,1,-1) == (2023,12,31)

    # weekday: 0001-01-01 Monday
    assert weekday_name(1,1,1) == "Monday"
    assert weekday_name(2024,1,1) == "Monday"
    assert weekday_name(2024,1,7) == "Sunday"

    # process_line examples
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

# ---------- Main ----------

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
