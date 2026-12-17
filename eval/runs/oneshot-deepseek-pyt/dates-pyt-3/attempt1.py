import sys

MIN_YEAR = 1
MAX_YEAR = 9999

def is_leap(y):
    return (y % 4 == 0 and y % 100 != 0) or (y % 400 == 0)

def days_in_month(y, m):
    if m == 2:
        return 29 if is_leap(y) else 28
    if m in (4, 6, 9, 11):
        return 30
    return 31

def valid_date(y, m, d):
    if not (MIN_YEAR <= y <= MAX_YEAR):
        return False
    if not (1 <= m <= 12):
        return False
    if not (1 <= d <= days_in_month(y, m)):
        return False
    return True

def days_from_civil(y, m, d):
    # days since 0000-03-01 (proleptic Gregorian), Howard Hinnant style
    yy = y - (1 if m <= 2 else 0)
    era = yy // 400
    yoe = yy - era * 400
    doy = (153 * (m + (-3 if m > 2 else 9)) + 2) // 5 + d - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    return era * 146097 + doe

def civil_from_days(z):
    z += 719468
    era = z // 146097
    doe = z - era * 146097
    yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365
    y = yoe + era * 400
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    d = doy - (153 * mp + 2) // 5 + 1
    m = mp + (3 if mp < 10 else -9)
    y += 1 if m <= 2 else 0
    return y, m, d

def parse_date(s):
    if len(s) != 10 or s[4] != '-' or s[7] != '-':
        return None
    for i in (0, 1, 2, 3, 5, 6, 8, 9):
        if not s[i].isdigit():
            return None
    y = int(s[0:4]); m = int(s[5:7]); d = int(s[8:10])
    if not valid_date(y, m, d):
        return None
    return (y, m, d)

def parse_int(s):
    if s == '':
        return None
    i = 0
    if s[0] == '-':
        if len(s) == 1:
            return None
        i = 1
    for c in s[i:]:
        if not c.isdigit():
            return None
    return int(s)

def format_date(y, m, d):
    return f"{y:04d}-{m:02d}-{d:02d}"

def in_range(y, m, d):
    return MIN_YEAR <= y <= MAX_YEAR

def add_days(date, n):
    y, m, d = date
    z = days_from_civil(y, m, d) + n
    ry, rm, rd = civil_from_days(z)
    if not in_range(ry, rm, rd):
        return None
    return (ry, rm, rd)

def diff_days(d1, d2):
    return days_from_civil(*d1) - days_from_civil(*d2)

WEEKDAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

def weekday_name(date):
    y, m, d = date
    # 0001-01-01 was a Monday
    z = days_from_civil(y, m, d) - days_from_civil(1, 1, 1)
    return WEEKDAY_NAMES[z % 7]

def process_line(line):
    parts = line.split(' ')
    if len(parts) == 3 and parts[1] == '+':
        d = parse_date(parts[0])
        n = parse_int(parts[2])
        if d is None or n is None:
            return "ERR"
        r = add_days(d, n)
        if r is None:
            return "ERR"
        return format_date(*r)
    if len(parts) == 3 and parts[1] == '-':
        d1 = parse_date(parts[0])
        d2 = parse_date(parts[2])
        if d1 is None or d2 is None:
            return "ERR"
        return str(diff_days(d1, d2))
    if len(parts) == 2 and parts[0] == 'weekday':
        d = parse_date(parts[1])
        if d is None:
            return "ERR"
        return weekday_name(d)
    return "ERR"

def selftest():
    # leap year rules
    assert is_leap(2000) is True
    assert is_leap(1900) is False
    assert is_leap(2024) is True
    assert is_leap(2023) is False
    assert is_leap(4) is True
    assert is_leap(1) is False
    # days in month
    assert days_in_month(2024, 2) == 29
    assert days_in_month(2023, 2) == 28
    assert days_in_month(2023, 4) == 30
    assert days_in_month(2023, 1) == 31
    # valid date
    assert valid_date(2023, 2, 29) is False
    assert valid_date(2024, 2, 29) is True
    assert valid_date(0, 1, 1) is False
    assert valid_date(10000, 1, 1) is False
    assert valid_date(2023, 13, 1) is False
    assert valid_date(2023, 1, 0) is False
    # parse date
    assert parse_date("2024-02-28") == (2024, 2, 28)
    assert parse_date("2023-02-29") is None
    assert parse_date("2024-2-28") is None
    assert parse_date("2024-02-28x") is None
    assert parse_date("0000-01-01") is None
    # parse int
    assert parse_int("5") == 5
    assert parse_int("-5") == -5
    assert parse_int("+5") is None
    assert parse_int("") is None
    assert parse_int("-") is None
    assert parse_int("1a") is None
    # round trip civil
    for y in (1, 4, 100, 400, 1582, 2000, 2024, 9999):
        for m in (1, 2, 3, 12):
            for d in (1, 15, days_in_month(y, m)):
                z = days_from_civil(y, m, d)
                assert civil_from_days(z) == (y, m, d)
    # add days examples
    assert add_days((2024, 2, 28), 2) == (2024, 3, 1)
    assert add_days((2023, 12, 31), 1) == (2024, 1, 1)
    assert add_days((2024, 1, 1), -1) == (2023, 12, 31)
    assert add_days((9999, 12, 31), 1) is None
    assert add_days((1, 1, 1), -1) is None
    # diff
    assert diff_days((2024, 3, 1), (2023, 3, 1)) == 366
    assert diff_days((2023, 3, 1), (2024, 3, 1)) == -366
    assert diff_days((2024, 1, 1), (2024, 1, 1)) == 0
    # weekday
    assert weekday_name((2024, 1, 1)) == "Monday"
    assert weekday_name((1, 1, 1)) == "Monday"
    # process line
    assert process_line("2024-02-28 + 2") == "2024-03-01"
    assert process_line("2024-03-01 - 2023-03-01") == "366"
    assert process_line("weekday 2024-01-01") == "Monday"
    assert process_line("2023-02-29 + 1") == "ERR"
    assert process_line("2024-02-28+2") == "ERR"
    assert process_line("2024-02-28  +  2") == "ERR"
    assert process_line("weekday 2024-01-01 extra") == "ERR"
    assert process_line("") == "ERR"

def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line == '':
            continue
        out.append(process_line(line))
    sys.stdout.write('\n'.join(out) + ('\n' if out else ''))

if __name__ == "__main__":
    main()
