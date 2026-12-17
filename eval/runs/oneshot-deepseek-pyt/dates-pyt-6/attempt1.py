import sys

MIN_YEAR = 1
MAX_YEAR = 9999

MONTH_DAYS = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def is_leap(y):
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)


def days_in_month(y, m):
    if m == 2 and is_leap(y):
        return 29
    return MONTH_DAYS[m]


def valid_date(y, m, d):
    if not (MIN_YEAR <= y <= MAX_YEAR):
        return False
    if not (1 <= m <= 12):
        return False
    if not (1 <= d <= days_in_month(y, m)):
        return False
    return True


def parse_date(s):
    """Parse YYYY-MM-DD strictly. Return (y,m,d) or None."""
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
    """Days since 0001-01-01 (which is ordinal 0)."""
    # days before year y
    days = 0
    # count full years before y
    days += (y - 1) * 365
    days += (y - 1) // 4
    days -= (y - 1) // 100
    days += (y - 1) // 400
    # days before month m in year y
    for mm in range(1, m):
        days += days_in_month(y, mm)
    days += d - 1
    return days


def from_ordinal(n):
    """Convert ordinal (0 = 0001-01-01) to (y,m,d). Assumes valid range."""
    # find year
    y = 1
    # approximate then adjust
    # Use binary search for safety
    lo, hi = MIN_YEAR, MAX_YEAR
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if to_ordinal(mid, 1, 1) <= n:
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


def weekday_index(y, m, d):
    # 0001-01-01 is Monday (index 0)
    return to_ordinal(y, m, d) % 7


def process_line(line):
    tokens = line.split(' ')
    if len(tokens) != 3:
        return "ERR"
    a, op, b = tokens

    if op == '+':
        dt = parse_date(a)
        if dt is None:
            return "ERR"
        # b must be an integer
        if not is_integer_token(b):
            return "ERR"
        n = int(b)
        ord0 = to_ordinal(*dt)
        new_ord = ord0 + n
        max_ord = to_ordinal(MAX_YEAR, 12, 31)
        if new_ord < 0 or new_ord > max_ord:
            return "ERR"
        return format_date(*from_ordinal(new_ord))

    if op == '-':
        dt1 = parse_date(a)
        dt2 = parse_date(b)
        if dt1 is None or dt2 is None:
            return "ERR"
        return str(to_ordinal(*dt1) - to_ordinal(*dt2))

    if op == 'weekday':
        # here a == 'weekday', b is the date
        if a != 'weekday':
            return "ERR"
        dt = parse_date(b)
        if dt is None:
            return "ERR"
        return WEEKDAYS[weekday_index(*dt)]

    return "ERR"


def is_integer_token(s):
    if s == '':
        return False
    if s[0] in '+-':
        rest = s[1:]
    else:
        rest = s
    if rest == '':
        return False
    return rest.isdigit()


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


def selftest():
    # leap year rules
    assert is_leap(2024) is True
    assert is_leap(2023) is False
    assert is_leap(1900) is False
    assert is_leap(2000) is True
    assert is_leap(1600) is True
    assert is_leap(1700) is False

    # days in month
    assert days_in_month(2024, 2) == 29
    assert days_in_month(2023, 2) == 28
    assert days_in_month(2023, 4) == 30
    assert days_in_month(2023, 1) == 31

    # valid dates
    assert valid_date(2024, 2, 29) is True
    assert valid_date(2023, 2, 29) is False
    assert valid_date(1, 1, 1) is True
    assert valid_date(9999, 12, 31) is True
    assert valid_date(0, 1, 1) is False
    assert valid_date(10000, 1, 1) is False
    assert valid_date(2023, 13, 1) is False
    assert valid_date(2023, 0, 1) is False
    assert valid_date(2023, 4, 31) is False

    # parse_date strictness
    assert parse_date("2024-02-29") == (2024, 2, 29)
    assert parse_date("2023-02-29") is None
    assert parse_date("2024-2-29") is None
    assert parse_date("2024-02-9") is None
    assert parse_date("2024-02-29 ") is None
    assert parse_date("2024/02/29") is None
    assert parse_date("0001-01-01") == (1, 1, 1)
    assert parse_date("9999-12-31") == (9999, 12, 31)

    # ordinal conversions
    assert to_ordinal(1, 1, 1) == 0
    assert to_ordinal(1, 1, 2) == 1
    assert to_ordinal(1, 2, 1) == 31
    assert to_ordinal(1, 3, 1) == 31 + 28
    assert to_ordinal(2, 1, 1) == 365
    assert to_ordinal(3, 1, 1) == 365 + 365  # 0002 not leap
    assert to_ordinal(5, 1, 1) == 365 * 4 + 1  # 0004 leap
    assert to_ordinal(2024, 2, 28) + 2 == to_ordinal(2024, 3, 1)
    assert to_ordinal(2024, 3, 1) - to_ordinal(2023, 3, 1) == 366
    assert to_ordinal(2023, 3, 1) - to_ordinal(2024, 3, 1) == -366

    # round trip
    for y, m, d in [(1, 1, 1), (9999, 12, 31), (2024, 2, 29), (1900, 3, 1), (2000, 2, 29)]:
        o = to_ordinal(y, m, d)
        assert from_ordinal(o) == (y, m, d)

    # weekday: 0001-01-01 Monday
    assert WEEKDAYS[weekday_index(1, 1, 1)] == "Monday"
    assert WEEKDAYS[weekday_index(1, 1, 2)] == "Tuesday"
    assert WEEKDAYS[weekday_index(2024, 1, 1)] == "Monday"
    assert WEEKDAYS[weekday_index(2023, 1, 1)] == "Sunday"
    assert WEEKDAYS[weekday_index(9999, 12, 31)] == "Friday"

    # process_line examples
    assert process_line("2024-02-28 + 2") == "2024-03-01"
    assert process_line("2024-03-01 - 2023-03-01") == "366"
    assert process_line("weekday 2024-01-01") == "Monday"
    assert process_line("2023-02-29 + 1") == "ERR"

    # malformed lines
    assert process_line("2024-01-01") == "ERR"
    assert process_line("2024-01-01 + ") == "ERR"
    assert process_line("2024-01-01  + 1") == "ERR"
    assert process_line("2024-01-01 + 1 ") == "ERR"
    assert process_line("2024-01-01 + x") == "ERR"
    assert process_line("2024-01-01 + 1.5") == "ERR"
    assert process_line("weekday  2024-01-01") == "ERR"
    assert process_line("2024-01-01 * 1") == "ERR"
    assert process_line("foo 2024-01-01") == "ERR"

    # negative and zero increments
    assert process_line("2024-01-01 + 0") == "2024-01-01"
    assert process_line("2024-01-01 + -1") == "2023-12-31"
    assert process_line("2024-03-01 + -1") == "2024-02-29"
    assert process_line("2023-03-01 + -1") == "2023-02-28"

    # range boundaries
    assert process_line("0001-01-01 + 0") == "0001-01-01"
    assert process_line("0001-01-01 + -1") == "ERR"
    assert process_line("9999-12-31 + 1") == "ERR"
    assert process_line("9999-12-31 + 0") == "9999-12-31"
    assert process_line("0001-01-01 - 0001-01-01") == "0"
    assert process_line("0001-01-01 - 9999-12-31") == str(-to_ordinal(9999, 12, 31))

    # large integer tokens
    assert process_line("2024-01-01 + 1000000000000") == "ERR"
    assert process_line("2024-01-01 + -1000000000000") == "ERR"

    # integer token validation
    assert is_integer_token("0") is True
    assert is_integer_token("-5") is True
    assert is_integer_token("+5") is True
    assert is_integer_token("") is False
    assert is_integer_token("-") is False
    assert is_integer_token("+") is False
    assert is_integer_token("1a") is False


if __name__ == "__main__":
    main()
