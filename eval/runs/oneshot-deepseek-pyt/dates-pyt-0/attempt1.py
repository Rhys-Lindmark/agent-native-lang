import sys

MIN_YEAR = 1
MAX_YEAR = 9999

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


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


def parse_date(s):
    # exact format YYYY-MM-DD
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
    # days since 0001-01-01, with 0001-01-01 = 0
    total = 0
    # count days in full years before y
    # days in year = 365 or 366
    y_prev = y - 1
    total += y_prev * 365 + y_prev // 4 - y_prev // 100 + y_prev // 400
    # days in months before m
    for mm in range(1, m):
        total += days_in_month(y, mm)
    total += d - 1
    return total


def from_ordinal(n):
    # convert ordinal back to (y,m,d), or None if out of range
    if n < 0:
        return None
    # max ordinal for 9999-12-31
    max_ord = to_ordinal(9999, 12, 31)
    if n > max_ord:
        return None
    # binary search year
    lo, hi = 1, 9999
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
    # 0001-01-01 is Monday (proleptic Gregorian)
    return to_ordinal(y, m, d) % 7


def process_line(line):
    tokens = line.split(' ')
    # tokens separated by single spaces means exactly one space between, no leading/trailing
    if line != ' '.join(tokens):
        return "ERR"
    if len(tokens) == 3 and tokens[1] == '+':
        date = parse_date(tokens[0])
        if date is None:
            return "ERR"
        ns = tokens[2]
        # integer, may be negative
        if not is_integer_str(ns):
            return "ERR"
        n = int(ns)
        ordv = to_ordinal(*date) + n
        res = from_ordinal(ordv)
        if res is None:
            return "ERR"
        return format_date(*res)
    elif len(tokens) == 3 and tokens[1] == '-':
        d1 = parse_date(tokens[0])
        d2 = parse_date(tokens[2])
        if d1 is None or d2 is None:
            return "ERR"
        return str(to_ordinal(*d1) - to_ordinal(*d2))
    elif len(tokens) == 2 and tokens[0] == 'weekday':
        date = parse_date(tokens[1])
        if date is None:
            return "ERR"
        return WEEKDAYS[weekday_index(*date)]
    else:
        return "ERR"


def is_integer_str(s):
    if not s:
        return False
    if s[0] in '+-':
        if len(s) == 1:
            return False
        return s[1:].isdigit()
    return s.isdigit()


def selftest():
    # leap year rules
    assert is_leap(2024) is True
    assert is_leap(2023) is False
    assert is_leap(1900) is False
    assert is_leap(2000) is True
    assert is_leap(1600) is True
    assert is_leap(1700) is False
    assert is_leap(4) is True
    assert is_leap(1) is False

    # days in month
    assert days_in_month(2024, 2) == 29
    assert days_in_month(2023, 2) == 28
    assert days_in_month(2023, 4) == 30
    assert days_in_month(2023, 12) == 31

    # valid date
    assert valid_date(2024, 2, 29) is True
    assert valid_date(2023, 2, 29) is False
    assert valid_date(0, 1, 1) is False
    assert valid_date(10000, 1, 1) is False
    assert valid_date(2023, 13, 1) is False
    assert valid_date(2023, 0, 1) is False
    assert valid_date(2023, 1, 0) is False

    # parse_date
    assert parse_date("2024-01-01") == (2024, 1, 1)
    assert parse_date("0001-01-01") == (1, 1, 1)
    assert parse_date("9999-12-31") == (9999, 12, 31)
    assert parse_date("2023-02-29") is None
    assert parse_date("2024-13-01") is None
    assert parse_date("2024-1-01") is None
    assert parse_date("2024-01-1") is None
    assert parse_date("2024/01/01") is None
    assert parse_date(" 2024-01-01") is None
    assert parse_date("2024-01-01 ") is None
    assert parse_date("abcd-01-01") is None

    # ordinal roundtrip
    assert to_ordinal(1, 1, 1) == 0
    assert to_ordinal(1, 1, 2) == 1
    assert to_ordinal(1, 2, 1) == 31
    assert to_ordinal(2, 1, 1) == 365
    assert to_ordinal(2024, 1, 1) == to_ordinal(2023, 12, 31) + 1
    assert to_ordinal(2024, 12, 31) - to_ordinal(2024, 1, 1) == 365

    for y, m, d in [(1, 1, 1), (2024, 2, 29), (9999, 12, 31), (2000, 12, 31), (1900, 3, 1)]:
        assert from_ordinal(to_ordinal(y, m, d)) == (y, m, d)

    # from_ordinal boundaries
    assert from_ordinal(0) == (1, 1, 1)
    assert from_ordinal(-1) is None
    assert from_ordinal(to_ordinal(9999, 12, 31)) == (9999, 12, 31)
    assert from_ordinal(to_ordinal(9999, 12, 31) + 1) is None

    # weekday: 0001-01-01 is Monday
    assert weekday_index(1, 1, 1) == 0
    assert WEEKDAYS[weekday_index(2024, 1, 1)] == "Monday"
    assert WEEKDAYS[weekday_index(2024, 1, 2)] == "Tuesday"
    assert WEEKDAYS[weekday_index(2024, 1, 7)] == "Sunday"
    assert WEEKDAYS[weekday_index(2023, 12, 31)] == "Sunday"

    # format
    assert format_date(1, 1, 1) == "0001-01-01"
    assert format_date(2024, 3, 1) == "2024-03-01"
    assert format_date(9999, 12, 31) == "9999-12-31"

    # process_line examples
    assert process_line("2024-02-28 + 2") == "2024-03-01"
    assert process_line("2024-03-01 - 2023-03-01") == "366"
    assert process_line("weekday 2024-01-01") == "Monday"
    assert process_line("2023-02-29 + 1") == "ERR"

    # process_line edges
    assert process_line("2024-01-01 + 0") == "2024-01-01"
    assert process_line("2024-01-01 + -1") == "2023-12-31"
    assert process_line("0001-01-01 + -1") == "ERR"
    assert process_line("9999-12-31 + 1") == "ERR"
    assert process_line("2024-01-01 - 2024-01-01") == "0"
    assert process_line("2024-01-01 - 2024-01-02") == "-1"
    assert process_line("weekday 0001-01-01") == "Monday"
    assert process_line("weekday 9999-12-31") == "Friday"
    assert process_line("2024-01-01+1") == "ERR"
    assert process_line("2024-01-01  + 1") == "ERR"
    assert process_line(" 2024-01-01 + 1") == "ERR"
    assert process_line("2024-01-01 + 1 ") == "ERR"
    assert process_line("2024-01-01 + 1.5") == "ERR"
    assert process_line("2024-01-01 + +") == "ERR"
    assert process_line("2024-01-01 + -") == "ERR"
    assert process_line("weekday") == "ERR"
    assert process_line("weekday 2024-01-01 extra") == "ERR"
    assert process_line("2024-01-01") == "ERR"
    assert process_line("") == "ERR"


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
