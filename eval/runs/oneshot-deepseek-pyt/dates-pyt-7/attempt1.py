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


DAYS_BEFORE_MONTH = [0, 0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]


def parse_date(s):
    if len(s) != 10 or s[4] != '-' or s[7] != '-':
        return None
    y, m, d = s[0:4], s[5:7], s[8:10]
    if not (y.isdigit() and m.isdigit() and d.isdigit()):
        return None
    y, m, d = int(y), int(m), int(d)
    if not (MIN_YEAR <= y <= MAX_YEAR):
        return None
    if not (1 <= m <= 12):
        return None
    if not (1 <= d <= days_in_month(y, m)):
        return None
    return (y, m, d)


def to_ordinal(date):
    y, m, d = date
    days = (y - 1) * 365 + (y - 1) // 4 - (y - 1) // 100 + (y - 1) // 400
    days += DAYS_BEFORE_MONTH[m]
    if m > 2 and is_leap(y):
        days += 1
    days += d
    return days


def from_ordinal(n):
    if n < 1:
        return None
    # estimate year
    y = (n - 1) // 365 + 1
    # adjust
    while to_ordinal((y, 1, 1)) > n:
        y -= 1
    while to_ordinal((y + 1, 1, 1)) <= n:
        y += 1
    if y > MAX_YEAR:
        return None
    rem = n - to_ordinal((y, 1, 1)) + 1
    m = 1
    while m <= 12:
        dim = days_in_month(y, m)
        if rem <= dim:
            return (y, m, rem)
        rem -= dim
        m += 1
    return None


def format_date(date):
    y, m, d = date
    return f"{y:04d}-{m:02d}-{d:02d}"


WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def weekday_name(date):
    # 0001-01-01 is a Monday in proleptic Gregorian
    return WEEKDAYS[(to_ordinal(date) - 1) % 7]


def is_int_token(s):
    if s == "":
        return False
    if s[0] in "+-":
        if len(s) == 1:
            return False
        return s[1:].isdigit()
    return s.isdigit()


def process_line(line):
    parts = line.split(' ')
    # Reject if any empty token or wrong spacing (split by single space)
    if any(p == '' for p in parts):
        return "ERR"
    if len(parts) == 3 and parts[1] == '+':
        d = parse_date(parts[0])
        if d is None or not is_int_token(parts[2]):
            return "ERR"
        n = int(parts[2])
        try:
            res = to_ordinal(d) + n
        except Exception:
            return "ERR"
        nd = from_ordinal(res)
        if nd is None:
            return "ERR"
        return format_date(nd)
    if len(parts) == 3 and parts[1] == '-':
        d1 = parse_date(parts[0])
        d2 = parse_date(parts[2])
        if d1 is None or d2 is None:
            return "ERR"
        return str(to_ordinal(d1) - to_ordinal(d2))
    if len(parts) == 2 and parts[0] == 'weekday':
        d = parse_date(parts[1])
        if d is None:
            return "ERR"
        return weekday_name(d)
    return "ERR"


def selftest():
    # Leap year rules
    assert is_leap(2000) is True
    assert is_leap(1900) is False
    assert is_leap(2024) is True
    assert is_leap(2023) is False
    assert is_leap(4) is True
    assert is_leap(1) is False
    # days in month
    assert days_in_month(2023, 2) == 28
    assert days_in_month(2024, 2) == 29
    assert days_in_month(2023, 4) == 30
    assert days_in_month(2023, 12) == 31
    # parse valid
    assert parse_date("2024-02-29") == (2024, 2, 29)
    assert parse_date("0001-01-01") == (1, 1, 1)
    assert parse_date("9999-12-31") == (9999, 12, 31)
    # parse invalid
    assert parse_date("2023-02-29") is None
    assert parse_date("2023-13-01") is None
    assert parse_date("2023-00-01") is None
    assert parse_date("2023-01-00") is None
    assert parse_date("2023-1-01") is None
    assert parse_date("2023-01-1") is None
    assert parse_date("0000-01-01") is None
    assert parse_date("10000-01-01") is None
    assert parse_date("2023/01/01") is None
    assert parse_date("2023-01-01x") is None
    # ordinal round trip
    assert to_ordinal((1, 1, 1)) == 1
    assert from_ordinal(1) == (1, 1, 1)
    for date in [(1, 1, 1), (2024, 2, 29), (9999, 12, 31), (2000, 3, 1), (1900, 3, 1)]:
        assert from_ordinal(to_ordinal(date)) == date
    assert to_ordinal((1, 1, 2)) - to_ordinal((1, 1, 1)) == 1
    assert to_ordinal((1, 12, 31)) == 365
    assert to_ordinal((2, 1, 1)) == 366
    assert to_ordinal((1, 3, 1)) - to_ordinal((1, 2, 28)) == 1
    # weekday
    assert weekday_name((2024, 1, 1)) == "Monday"
    assert weekday_name((1, 1, 1)) == "Monday"
    assert weekday_name((2023, 1, 1)) == "Sunday"
    assert weekday_name((2024, 2, 29)) == "Thursday"
    # process_line
    assert process_line("2024-02-28 + 2") == "2024-03-01"
    assert process_line("2024-03-01 - 2023-03-01") == "366"
    assert process_line("weekday 2024-01-01") == "Monday"
    assert process_line("2023-02-29 + 1") == "ERR"
    assert process_line("2024-01-01 + 0") == "2024-01-01"
    assert process_line("0001-01-01 - 1") == "ERR"
    assert process_line("9999-12-31 + 1") == "ERR"
    assert process_line("0001-01-01 + -1") == "ERR"
    assert process_line("2024-01-01 - 2024-01-01") == "0"
    assert process_line("2024-01-01  + 1") == "ERR"
    assert process_line(" 2024-01-01 + 1") == "ERR"
    assert process_line("2024-01-01 + 1 ") == "ERR"
    assert process_line("2024-01-01 + 1x") == "ERR"
    assert process_line("2024-01-01 +") == "ERR"
    assert process_line("weekday") == "ERR"
    assert process_line("weekday 2023-02-29") == "ERR"
    assert process_line("2024-01-01 * 1") == "ERR"
    assert process_line("") == "ERR"
    assert process_line("2024-01-01") == "ERR"
    # negative result
    assert process_line("2024-01-01 + -1") == "2023-12-31"
    assert process_line("2024-01-01 - 2024-01-02") == "-1"
    # boundary valid
    assert process_line("9999-12-31 + 0") == "9999-12-31"
    assert process_line("0001-01-01 + 0") == "0001-01-01"
    assert process_line("0001-01-02 + -1") == "0001-01-01"


def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        out.append(process_line(line))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == "__main__":
    main()
