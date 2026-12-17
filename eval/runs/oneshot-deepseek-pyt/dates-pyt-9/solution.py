import sys

MIN_YEAR = 1
MAX_YEAR = 9999


def is_leap(y):
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)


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
    # Days since 0001-01-01 (which is day 0). Proleptic Gregorian.
    y -= 1
    era = y // 400
    yoe = y - era * 400
    doy = (153 * (m - 3 if m > 2 else m + 9) + 2) // 5 + d - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    return era * 146097 + doe


def civil_from_days(z):
    # Inverse of days_from_civil.
    z += 1
    era = (z - 1) // 146097
    doe = z - era * 146097
    yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365
    y = yoe + era * 400
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    d = doy - (153 * mp + 2) // 5 + 1
    m = mp + 3 if mp < 10 else mp - 9
    if m <= 2:
        y += 1
    return y, m, d


def parse_date(s):
    if len(s) != 10 or s[4] != '-' or s[7] != '-':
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


def in_range(y, m, d):
    return MIN_YEAR <= y <= MAX_YEAR


def add_days(date, n):
    y, m, d = date
    z = days_from_civil(y, m, d) + n
    # range check: 0001-01-01 is day 0, 9999-12-31 is day X
    max_z = days_from_civil(9999, 12, 31)
    if z < 0 or z > max_z:
        return None
    return civil_from_days(z)


def diff_days(d1, d2):
    return days_from_civil(*d1) - days_from_civil(*d2)


def weekday_name(date):
    y, m, d = date
    z = days_from_civil(y, m, d)
    # 0001-01-01 is a Monday (proleptic Gregorian).
    names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    return names[z % 7]


def process_line(line):
    tokens = line.split(' ')
    if len(tokens) == 3:
        a, op, b = tokens
        if op == '+':
            date = parse_date(a)
            if date is None:
                return "ERR"
            # b must be integer
            try:
                n = int(b)
            except ValueError:
                return "ERR"
            # ensure integer string valid (no weird formats like "+5" are fine for int)
            res = add_days(date, n)
            if res is None:
                return "ERR"
            return format_date(*res)
        elif op == '-':
            d1 = parse_date(a)
            d2 = parse_date(b)
            if d1 is None or d2 is None:
                return "ERR"
            return str(diff_days(d1, d2))
        else:
            return "ERR"
    elif len(tokens) == 2:
        kw, a = tokens
        if kw != 'weekday':
            return "ERR"
        date = parse_date(a)
        if date is None:
            return "ERR"
        return weekday_name(date)
    else:
        return "ERR"


def selftest():
    # leap year rules
    assert is_leap(2000) is True
    assert is_leap(1900) is False
    assert is_leap(2024) is True
    assert is_leap(2023) is False
    assert is_leap(4) is True
    assert is_leap(100) is False
    assert is_leap(400) is True

    # days in month
    assert days_in_month(2024, 2) == 29
    assert days_in_month(2023, 2) == 28
    assert days_in_month(2023, 4) == 30
    assert days_in_month(2023, 1) == 31

    # valid date
    assert valid_date(2023, 2, 28) is True
    assert valid_date(2023, 2, 29) is False
    assert valid_date(2024, 2, 29) is True
    assert valid_date(0, 1, 1) is False
    assert valid_date(10000, 1, 1) is False
    assert valid_date(2023, 13, 1) is False
    assert valid_date(2023, 0, 1) is False
    assert valid_date(2023, 1, 0) is False
    assert valid_date(2023, 1, 32) is False

    # parse
    assert parse_date("2024-02-29") == (2024, 2, 29)
    assert parse_date("2023-02-29") is None
    assert parse_date("2024-2-29") is None
    assert parse_date("2024-02-29x") is None
    assert parse_date("abcd-02-29") is None
    assert parse_date("0001-01-01") == (1, 1, 1)
    assert parse_date("9999-12-31") == (9999, 12, 31)

    # roundtrip days_from_civil / civil_from_days
    assert days_from_civil(1, 1, 1) == 0
    assert civil_from_days(0) == (1, 1, 1)
    assert days_from_civil(2024, 2, 28) + 2 == days_from_civil(2024, 3, 1)
    for y, m, d in [(1, 1, 1), (1, 12, 31), (4, 2, 29), (100, 3, 1), (400, 2, 29),
                    (1900, 3, 1), (2000, 2, 29), (2023, 12, 31), (2024, 2, 29),
                    (9999, 12, 31)]:
        z = days_from_civil(y, m, d)
        assert civil_from_days(z) == (y, m, d)

    # add_days
    assert add_days((2024, 2, 28), 2) == (2024, 3, 1)
    assert add_days((2024, 3, 1), -2) == (2024, 2, 28)
    assert add_days((2024, 1, 1), -1) is None
    assert add_days((9999, 12, 31), 1) is None
    assert add_days((1, 1, 1), 0) == (1, 1, 1)
    assert add_days((2023, 12, 31), 1) == (2024, 1, 1)
    assert add_days((2024, 2, 29), 1) == (2024, 3, 1)

    # diff
    assert diff_days((2024, 3, 1), (2023, 3, 1)) == 366
    assert diff_days((2023, 3, 1), (2024, 3, 1)) == -366
    assert diff_days((1, 1, 1), (1, 1, 1)) == 0
    assert diff_days((9999, 12, 31), (1, 1, 1)) == days_from_civil(9999, 12, 31)

    # weekday: 0001-01-01 Monday
    assert weekday_name((1, 1, 1)) == "Monday"
    assert weekday_name((2024, 1, 1)) == "Monday"
    assert weekday_name((2023, 1, 1)) == "Sunday"

    # process_line
    assert process_line("2024-02-28 + 2") == "2024-03-01"
    assert process_line("2024-03-01 - 2023-03-01") == "366"
    assert process_line("weekday 2024-01-01") == "Monday"
    assert process_line("2023-02-29 + 1") == "ERR"
    assert process_line("2024-01-01 + 0") == "2024-01-01"
    assert process_line("2024-01-01 - -1") == "ERR"
    assert process_line("2024-01-01 + x") == "ERR"
    assert process_line("2024-01-01 + 1 2") == "ERR"
    assert process_line("weekday 2023-02-29") == "ERR"
    assert process_line("foo 2024-01-01") == "ERR"
    assert process_line("2024-01-01 + 999999999") == "ERR"
    assert process_line("0001-01-01 - 1") == "ERR"
    assert process_line("9999-12-31 + 1") == "ERR"
    assert process_line("0001-01-01 + -1") == "ERR"


def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        out.append(process_line(line))
    sys.stdout.write('\n'.join(out) + ('\n' if out else ''))


if __name__ == "__main__":
    main()
