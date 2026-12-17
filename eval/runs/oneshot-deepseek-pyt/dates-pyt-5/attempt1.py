import sys

MIN_ORD = 1  # 0001-01-01
MAX_ORD = 3652059  # 9999-12-31


def is_leap(y):
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)


def days_in_month(y, m):
    if m == 2:
        return 29 if is_leap(y) else 28
    if m in (4, 6, 9, 11):
        return 30
    return 31


def valid_date(y, m, d):
    if y < 1 or y > 9999:
        return False
    if m < 1 or m > 12:
        return False
    if d < 1 or d > days_in_month(y, m):
        return False
    return True


def parse_date(s):
    """Parse YYYY-MM-DD strictly; return (y,m,d) or None."""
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


def to_ordinal(y, m, d):
    """Days since 0001-01-01 (which is ordinal 1)."""
    y1 = y - 1
    days = y1 * 365 + y1 // 4 - y1 // 100 + y1 // 400
    for mm in range(1, m):
        days += days_in_month(y, mm)
    days += d
    return days


def from_ordinal(n):
    """Convert ordinal (1..MAX_ORD) to (y,m,d)."""
    if n < MIN_ORD or n > MAX_ORD:
        return None
    # Estimate year
    y = (n - 1) // 365 + 1
    # Adjust
    while to_ordinal(y, 1, 1) > n:
        y -= 1
    while y < 9999 and to_ordinal(y + 1, 1, 1) <= n:
        y += 1
    rem = n - to_ordinal(y, 1, 1)  # 0-based day within year
    m = 1
    while True:
        dim = days_in_month(y, m)
        if rem < dim:
            d = rem + 1
            return (y, m, d)
        rem -= dim
        m += 1


def format_date(y, m, d):
    return f"{y:04d}-{m:02d}-{d:02d}"


WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def weekday_name(y, m, d):
    # 0001-01-01 is a Monday (proleptic Gregorian).
    ord_ = to_ordinal(y, m, d)
    return WEEKDAYS[(ord_ - 1) % 7]


def parse_int(s):
    """Strict integer parse: optional leading '-', then digits only."""
    if not s:
        return None
    if s[0] == '-':
        digits = s[1:]
        if not digits or not digits.isdigit():
            return None
        return -int(digits)
    if not s.isdigit():
        return None
    return int(s)


def process_line(line):
    tokens = line.split(' ')
    # Tokens separated by single spaces; no empty tokens allowed.
    if any(t == '' for t in tokens):
        return "ERR"

    if len(tokens) == 3 and tokens[1] == '+':
        date = parse_date(tokens[0])
        n = parse_int(tokens[2])
        if date is None or n is None:
            return "ERR"
        ord_ = to_ordinal(*date) + n
        res = from_ordinal(ord_)
        if res is None:
            return "ERR"
        return format_date(*res)

    if len(tokens) == 3 and tokens[1] == '-':
        d1 = parse_date(tokens[0])
        d2 = parse_date(tokens[2])
        if d1 is None or d2 is None:
            return "ERR"
        return str(to_ordinal(*d1) - to_ordinal(*d2))

    if len(tokens) == 2 and tokens[0] == 'weekday':
        date = parse_date(tokens[1])
        if date is None:
            return "ERR"
        return weekday_name(*date)

    return "ERR"


def selftest():
    # Leap year rules
    assert is_leap(2000) is True
    assert is_leap(1900) is False
    assert is_leap(2024) is True
    assert is_leap(2023) is False
    assert is_leap(4) is True
    assert is_leap(400) is True
    assert is_leap(100) is False

    # days_in_month
    assert days_in_month(2024, 2) == 29
    assert days_in_month(2023, 2) == 28
    assert days_in_month(2024, 4) == 30
    assert days_in_month(2024, 12) == 31

    # valid_date
    assert valid_date(2024, 2, 29) is True
    assert valid_date(2023, 2, 29) is False
    assert valid_date(0, 1, 1) is False
    assert valid_date(10000, 1, 1) is False
    assert valid_date(2024, 13, 1) is False
    assert valid_date(2024, 0, 1) is False
    assert valid_date(2024, 1, 0) is False
    assert valid_date(2024, 1, 32) is False

    # parse_date strictness
    assert parse_date("2024-02-29") == (2024, 2, 29)
    assert parse_date("2023-02-29") is None
    assert parse_date("2024-2-29") is None
    assert parse_date("2024-02-9") is None
    assert parse_date("0001-01-01") == (1, 1, 1)
    assert parse_date("9999-12-31") == (9999, 12, 31)
    assert parse_date("0000-01-01") is None
    assert parse_date("2024/02/29") is None
    assert parse_date("2024-02-29 ") is None
    assert parse_date(" 2024-02-29") is None
    assert parse_date("2024-02-2a") is None
    assert parse_date("2024-02-2") is None
    assert parse_date("2024-02-290") is None

    # to_ordinal / from_ordinal roundtrips
    assert to_ordinal(1, 1, 1) == 1
    assert to_ordinal(9999, 12, 31) == MAX_ORD
    assert from_ordinal(1) == (1, 1, 1)
    assert from_ordinal(MAX_ORD) == (9999, 12, 31)
    assert from_ordinal(0) is None
    assert from_ordinal(MAX_ORD + 1) is None
    for s in ["0001-01-01", "0001-12-31", "1900-02-28", "1900-03-01",
              "2000-02-29", "2000-03-01", "2023-12-31", "2024-01-01",
              "2024-02-29", "2024-03-01", "9999-12-31"]:
        y, m, d = parse_date(s)
        assert from_ordinal(to_ordinal(y, m, d)) == (y, m, d)

    # Ordinal differences
    assert to_ordinal(2024, 3, 1) - to_ordinal(2023, 3, 1) == 366
    assert to_ordinal(2023, 3, 1) - to_ordinal(2024, 3, 1) == -366
    assert to_ordinal(2024, 1, 1) - to_ordinal(2024, 1, 1) == 0
    # 1900 not leap: 1900-03-01 minus 1900-02-28 is 1
    assert to_ordinal(1900, 3, 1) - to_ordinal(1900, 2, 28) == 1
    # 2000 leap: 2000-03-01 minus 2000-02-28 is 2
    assert to_ordinal(2000, 3, 1) - to_ordinal(2000, 2, 28) == 2

    # Weekday: 0001-01-01 is Monday
    assert weekday_name(1, 1, 1) == "Monday"
    assert weekday_name(2024, 1, 1) == "Monday"
    assert weekday_name(2024, 2, 29) == "Thursday"
    assert weekday_name(2024, 3, 1) == "Friday"
    assert weekday_name(9999, 12, 31) == "Friday"

    # parse_int
    assert parse_int("0") == 0
    assert parse_int("5") == 5
    assert parse_int("-5") == -5
    assert parse_int("+5") is None
    assert parse_int("-") is None
    assert parse_int("") is None
    assert parse_int("1.5") is None
    assert parse_int(" 5") is None
    assert parse_int("5 ") is None
    assert parse_int("--5") is None

    # process_line: examples
    assert process_line("2024-02-28 + 2") == "2024-03-01"
    assert process_line("2024-03-01 - 2023-03-01") == "366"
    assert process_line("weekday 2024-01-01") == "Monday"
    assert process_line("2023-02-29 + 1") == "ERR"

    # process_line: malformed
    assert process_line("") == "ERR"
    assert process_line("2024-02-28  + 2") == "ERR"
    assert process_line("2024-02-28 + 2 ") == "ERR"
    assert process_line("2024-02-28 +2") == "ERR"
    assert process_line("2024-02-28+2") == "ERR"
    assert process_line("2024-02-28 +") == "ERR"
    assert process_line("2024-02-28 * 2") == "ERR"
    assert process_line("2024-02-28") == "ERR"
    assert process_line("weekday") == "ERR"
    assert process_line("weekday 2024-01-01 extra") == "ERR"
    assert process_line("Weekday 2024-01-01") == "ERR"
    assert process_line("weekday  2024-01-01") == "ERR"
    assert process_line("2024-02-28 - 2024-02-29") == "-1"
    assert process_line("2024-02-28 - 2023-02-29") == "ERR"

    # process_line: range boundaries
    assert process_line("0001-01-01 + 0") == "0001-01-01"
    assert process_line("0001-01-01 + -1") == "ERR"
    assert process_line("0001-01-01 - 1") == "ERR"
    assert process_line("9999-12-31 + 0") == "9999-12-31"
    assert process_line("9999-12-31 + 1") == "ERR"
    assert process_line("9999-12-31 - 1") == "9999-12-30"
    assert process_line("0001-01-01 + 365") == "0001-12-31"
    assert process_line("0001-01-01 + 366") == "0002-01-01"
    assert process_line("0001-01-01 - 0001-01-01") == "0"
    assert process_line("9999-12-31 - 0001-01-01") == str(MAX_ORD - 1)
    assert process_line("0001-01-01 - 9999-12-31") == str(-(MAX_ORD - 1))

    # Large jumps (negative and positive)
    assert process_line("2024-02-28 + -28") == "2024-01-31"
    assert process_line("2024-01-31 + 29") == "2024-02-29"
    assert process_line("2023-01-31 + 29") == "2023-03-01"
    assert process_line("2024-03-01 + -1") == "2024-02-29"
    assert process_line("2023-03-01 + -1") == "2023-02-28"

    # Weekday every day of week
    assert process_line("weekday 2024-01-01") == "Monday"
    assert process_line("weekday 2024-01-02") == "Tuesday"
    assert process_line("weekday 2024-01-03") == "Wednesday"
    assert process_line("weekday 2024-01-04") == "Thursday"
    assert process_line("weekday 2024-01-05") == "Friday"
    assert process_line("weekday 2024-01-06") == "Saturday"
    assert process_line("weekday 2024-01-07") == "Sunday"
    assert process_line("weekday 2024-01-08") == "Monday"

    # Invalid dates in each form
    assert process_line("2023-02-29 + 1") == "ERR"
    assert process_line("2023-02-29 - 2023-02-28") == "ERR"
    assert process_line("weekday 2023-02-29") == "ERR"
    assert process_line("2023-04-31 + 1") == "ERR"
    assert process_line("2023-13-01 + 1") == "ERR"
    assert process_line("2023-00-01 + 1") == "ERR"
    assert process_line("2023-01-00 + 1") == "ERR"
    assert process_line("0000-01-01 + 1") == "ERR"
    assert process_line("10000-01-01 + 1") == "ERR"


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
