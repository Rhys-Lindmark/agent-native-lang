import sys

MIN_YEAR = 1
MAX_YEAR = 9999
MIN_DATE = (1, 1, 1)
MAX_DATE = (9999, 12, 31)

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def is_leap(year):
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def days_in_month(year, month):
    if month == 2:
        return 29 if is_leap(year) else 28
    if month in (4, 6, 9, 11):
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


def to_ordinal(y, m, d):
    # days since 0001-01-01 (which is ordinal 0)
    total = 0
    # count days in full years before y
    y2 = y - 1
    total += y2 * 365 + y2 // 4 - y2 // 100 + y2 // 400
    for mm in range(1, m):
        total += days_in_month(y, mm)
    total += d - 1
    return total


def from_ordinal(n):
    if n < 0:
        return None
    # find year
    y = 1
    # binary search for year
    lo, hi = 1, MAX_YEAR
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
    if not valid_date(y, m, d):
        return None
    return (y, m, d)


def ordinal_to_str(n):
    r = from_ordinal(n)
    if r is None:
        return None
    y, m, d = r
    if not (MIN_YEAR <= y <= MAX_YEAR):
        return None
    return f"{y:04d}-{m:02d}-{d:02d}"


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


def parse_int(s):
    if s == '' :
        return None
    if s[0] == '-':
        body = s[1:]
        if body == '' or not body.isdigit():
            return None
        return -int(body)
    if s[0] == '+':
        body = s[1:]
        if body == '' or not body.isdigit():
            return None
        return int(body)
    if not s.isdigit():
        return None
    return int(s)


def weekday_name(y, m, d):
    # 0001-01-01 is Monday (proleptic Gregorian)
    n = to_ordinal(y, m, d)
    return WEEKDAYS[n % 7]


def process_line(line):
    tokens = line.split(' ')
    if any(t == '' for t in tokens):
        return "ERR"
    if len(tokens) == 3 and tokens[1] == '+':
        dt = parse_date(tokens[0])
        n = parse_int(tokens[2])
        if dt is None or n is None:
            return "ERR"
        base = to_ordinal(*dt)
        target = base + n
        if target < 0:
            return "ERR"
        res = ordinal_to_str(target)
        if res is None:
            return "ERR"
        return res
    if len(tokens) == 3 and tokens[1] == '-':
        d1 = parse_date(tokens[0])
        d2 = parse_date(tokens[2])
        if d1 is None or d2 is None:
            return "ERR"
        return str(to_ordinal(*d1) - to_ordinal(*d2))
    if len(tokens) == 2 and tokens[0] == 'weekday':
        dt = parse_date(tokens[1])
        if dt is None:
            return "ERR"
        return weekday_name(*dt)
    return "ERR"


def selftest():
    # leap years
    assert is_leap(2000) is True
    assert is_leap(1900) is False
    assert is_leap(2024) is True
    assert is_leap(2023) is False
    assert is_leap(4) is True
    assert is_leap(100) is False
    assert is_leap(400) is True

    # days in month
    assert days_in_month(2023, 2) == 28
    assert days_in_month(2024, 2) == 29
    assert days_in_month(1900, 2) == 28
    assert days_in_month(2000, 2) == 29
    assert days_in_month(2023, 4) == 30
    assert days_in_month(2023, 12) == 31

    # valid dates
    assert valid_date(2023, 2, 29) is False
    assert valid_date(2024, 2, 29) is True
    assert valid_date(1, 1, 1) is True
    assert valid_date(9999, 12, 31) is True
    assert valid_date(0, 1, 1) is False
    assert valid_date(10000, 1, 1) is False
    assert valid_date(2023, 13, 1) is False
    assert valid_date(2023, 0, 1) is False
    assert valid_date(2023, 1, 0) is False
    assert valid_date(2023, 4, 31) is False

    # parse_date
    assert parse_date("2024-02-29") == (2024, 2, 29)
    assert parse_date("2023-02-29") is None
    assert parse_date("2024-2-29") is None
    assert parse_date("2024-02-29 ") is None
    assert parse_date("abcd-ef-gh") is None
    assert parse_date("0000-01-01") is None
    assert parse_date("10000-01-01") is None
    assert parse_date("2024/02/29") is None

    # parse_int
    assert parse_int("5") == 5
    assert parse_int("-5") == -5
    assert parse_int("+5") == 5
    assert parse_int("0") == 0
    assert parse_int("") is None
    assert parse_int("-") is None
    assert parse_int("+") is None
    assert parse_int("1a") is None
    assert parse_int("--5") is None

    # ordinal conversions
    assert to_ordinal(1, 1, 1) == 0
    assert to_ordinal(1, 1, 2) == 1
    assert to_ordinal(1, 2, 1) == 31
    assert to_ordinal(2, 1, 1) == 365
    assert to_ordinal(3, 1, 1) == 730
    assert to_ordinal(5, 1, 1) == 1461
    assert from_ordinal(0) == (1, 1, 1)
    assert from_ordinal(1) == (1, 1, 2)
    assert from_ordinal(365) == (2, 1, 1)
    assert from_ordinal(1461) == (5, 1, 1)
    assert from_ordinal(-1) is None

    # roundtrip
    for (y, m, d) in [(1, 1, 1), (2024, 2, 29), (9999, 12, 31), (2000, 2, 29), (1900, 3, 1)]:
        assert from_ordinal(to_ordinal(y, m, d)) == (y, m, d)

    # weekday: 0001-01-01 is Monday
    assert weekday_name(1, 1, 1) == "Monday"
    assert weekday_name(1, 1, 2) == "Tuesday"
    assert weekday_name(2024, 1, 1) == "Monday"
    assert weekday_name(2024, 3, 1) == "Friday"

    # process_line examples
    assert process_line("2024-02-28 + 2") == "2024-03-01"
    assert process_line("2024-03-01 - 2023-03-01") == "366"
    assert process_line("weekday 2024-01-01") == "Monday"
    assert process_line("2023-02-29 + 1") == "ERR"

    # edge cases
    assert process_line("9999-12-31 + 1") == "ERR"
    assert process_line("0001-01-01 - 1") == "ERR"
    assert process_line("0001-01-01 - 1 - 0001-01-01") == "ERR"
    assert process_line("0001-01-01 + 0") == "0001-01-01"
    assert process_line("0001-01-01 - 0001-01-01") == "0"
    assert process_line("9999-12-31 - 0001-01-01") == str(to_ordinal(9999, 12, 31))
    assert process_line("0001-01-01 + -1") == "ERR"
    assert process_line("0001-01-01 + -0") == "0001-01-01"
    assert process_line("2024-02-28 + 1") == "2024-02-29"
    assert process_line("2023-02-28 + 1") == "2023-03-01"
    assert process_line("2024-12-31 + 1") == "2025-01-01"
    assert process_line("2024-01-01 - 2023-12-31") == "1"
    assert process_line("2023-12-31 - 2024-01-01") == "-1"
    assert process_line("weekday 0001-01-01") == "Monday"
    assert process_line("weekday 9999-12-31") == "Friday"
    assert process_line("weekday 2023-02-29") == "ERR"
    assert process_line("2024-01-01 +") == "ERR"
    assert process_line("2024-01-01+1") == "ERR"
    assert process_line(" 2024-01-01 + 1") == "ERR"
    assert process_line("2024-01-01  + 1") == "ERR"
    assert process_line("2024-01-01 + 1 ") == "ERR"
    assert process_line("2024-01-01 + 1 extra") == "ERR"
    assert process_line("weekday  2024-01-01") == "ERR"
    assert process_line("") == "ERR"
    assert process_line("   ") == "ERR"
    assert process_line("2024-01-01 * 1") == "ERR"
    assert process_line("Weekday 2024-01-01") == "ERR"


def main():
    out_lines = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        out_lines.append(process_line(line))
    sys.stdout.write('\n'.join(out_lines))
    if out_lines:
        sys.stdout.write('\n')


if __name__ == "__main__":
    selftest()
    main()
