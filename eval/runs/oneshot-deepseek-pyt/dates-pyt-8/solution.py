import sys

MIN_YEAR = 1
MAX_YEAR = 9999

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# Days in month for non-leap year
DAYS_IN_MONTH = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


def is_leap(y):
    return (y % 4 == 0 and y % 100 != 0) or (y % 400 == 0)


def days_in_month(y, m):
    if m == 2 and is_leap(y):
        return 29
    return DAYS_IN_MONTH[m - 1]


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
    total = 0
    # days from years 1..y-1
    yy = y - 1
    total += yy * 365
    total += yy // 4 - yy // 100 + yy // 400
    for mm in range(1, m):
        total += days_in_month(y, mm)
    total += d - 1
    return total


def from_ordinal(n):
    """Convert ordinal back to (y,m,d). Return None if out of range."""
    if n < 0:
        return None
    # find year
    # start estimate
    y = 1 + (n * 400) // 146097
    # correct
    while True:
        start = to_ordinal(y, 1, 1)
        if start > n:
            y -= 1
            continue
        next_start = to_ordinal(y + 1, 1, 1) if y + 1 <= MAX_YEAR else None
        if next_start is None:
            # y == MAX_YEAR
            if n <= to_ordinal(MAX_YEAR, 12, 31):
                break
            else:
                return None
        if n < next_start:
            break
        y += 1
        if y > MAX_YEAR:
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
    if not valid_date(y, m, d):
        return None
    return (y, m, d)


def format_date(y, m, d):
    return f"{y:04d}-{m:02d}-{d:02d}"


def weekday_name(y, m, d):
    # 0001-01-01 is Monday
    n = to_ordinal(y, m, d)
    return WEEKDAYS[n % 7]


def process_line(line):
    tokens = line.split(' ')
    if len(tokens) != 3:
        return "ERR"
    if tokens[1] == '+':
        dt = parse_date(tokens[0])
        if dt is None:
            return "ERR"
        ns = tokens[2]
        if not _is_int(ns):
            return "ERR"
        n = int(ns)
        ordn = to_ordinal(*dt) + n
        res = from_ordinal(ordn)
        if res is None:
            return "ERR"
        return format_date(*res)
    elif tokens[1] == '-':
        d1 = parse_date(tokens[0])
        d2 = parse_date(tokens[2])
        if d1 is None or d2 is None:
            return "ERR"
        return str(to_ordinal(*d1) - to_ordinal(*d2))
    elif tokens[0] == 'weekday':
        dt = parse_date(tokens[1])
        if dt is None:
            return "ERR"
        # third token must be empty? Actually format is "weekday D" -> 2 tokens
        return "ERR"
    else:
        return "ERR"


def _is_int(s):
    if not s:
        return False
    i = 0
    if s[0] in '+-':
        i = 1
        if len(s) == 1:
            return False
    for c in s[i:]:
        if not ('0' <= c <= '9'):
            return False
    return True


def process_line_full(line):
    tokens = line.split(' ')
    if len(tokens) == 3 and tokens[1] in ('+', '-'):
        if tokens[1] == '+':
            dt = parse_date(tokens[0])
            if dt is None or not _is_int(tokens[2]):
                return "ERR"
            n = int(tokens[2])
            res = from_ordinal(to_ordinal(*dt) + n)
            if res is None:
                return "ERR"
            return format_date(*res)
        else:
            d1 = parse_date(tokens[0])
            d2 = parse_date(tokens[2])
            if d1 is None or d2 is None:
                return "ERR"
            return str(to_ordinal(*d1) - to_ordinal(*d2))
    elif len(tokens) == 2 and tokens[0] == 'weekday':
        dt = parse_date(tokens[1])
        if dt is None:
            return "ERR"
        return weekday_name(*dt)
    else:
        return "ERR"


def selftest():
    # leap year rules
    assert is_leap(2000) is True
    assert is_leap(1900) is False
    assert is_leap(2024) is True
    assert is_leap(2023) is False
    assert is_leap(1600) is True
    assert is_leap(1700) is False
    assert is_leap(4) is True
    assert is_leap(1) is False

    # days in month
    assert days_in_month(2024, 2) == 29
    assert days_in_month(2023, 2) == 28
    assert days_in_month(2023, 1) == 31
    assert days_in_month(2023, 4) == 30

    # valid dates
    assert valid_date(2024, 2, 29) is True
    assert valid_date(2023, 2, 29) is False
    assert valid_date(1, 1, 1) is True
    assert valid_date(9999, 12, 31) is True
    assert valid_date(0, 1, 1) is False
    assert valid_date(10000, 1, 1) is False
    assert valid_date(2023, 13, 1) is False
    assert valid_date(2023, 0, 1) is False
    assert valid_date(2023, 1, 0) is False
    assert valid_date(2023, 1, 32) is False

    # parse_date
    assert parse_date("2024-02-29") == (2024, 2, 29)
    assert parse_date("2023-02-29") is None
    assert parse_date("2024-2-29") is None
    assert parse_date("2024-02-29 ") is None
    assert parse_date("2024/02/29") is None
    assert parse_date("abcd-ef-gh") is None
    assert parse_date("0000-01-01") is None
    assert parse_date("0001-01-01") == (1, 1, 1)
    assert parse_date("9999-12-31") == (9999, 12, 31)

    # ordinals
    assert to_ordinal(1, 1, 1) == 0
    assert to_ordinal(1, 1, 2) == 1
    assert to_ordinal(1, 2, 1) == 31
    assert to_ordinal(2, 1, 1) == 365
    assert to_ordinal(2024, 1, 1) == to_ordinal(2023, 12, 31) + 1
    assert to_ordinal(2024, 3, 1) == to_ordinal(2024, 2, 28) + 2
    assert to_ordinal(2024, 3, 1) == to_ordinal(2024, 2, 29) + 1

    # from_ordinal round trip
    assert from_ordinal(0) == (1, 1, 1)
    assert from_ordinal(365) == (2, 1, 1)
    assert from_ordinal(to_ordinal(2024, 2, 29)) == (2024, 2, 29)
    assert from_ordinal(to_ordinal(9999, 12, 31)) == (9999, 12, 31)
    assert from_ordinal(-1) is None
    assert from_ordinal(to_ordinal(9999, 12, 31) + 1) is None

    # weekday: 0001-01-01 Monday
    assert weekday_name(1, 1, 1) == "Monday"
    assert weekday_name(1, 1, 7) == "Sunday"
    assert weekday_name(1, 1, 8) == "Monday"
    assert weekday_name(2024, 1, 1) == "Monday"
    assert weekday_name(2024, 3, 1) == "Friday"

    # process_line_full
    assert process_line_full("2024-02-28 + 2") == "2024-03-01"
    assert process_line_full("2024-03-01 - 2023-03-01") == "366"
    assert process_line_full("weekday 2024-01-01") == "Monday"
    assert process_line_full("2023-02-29 + 1") == "ERR"
    assert process_line_full("2024-01-01 + 0") == "2024-01-01"
    assert process_line_full("2024-01-01 + -1") == "2023-12-31"
    assert process_line_full("0001-01-01 + -1") == "ERR"
    assert process_line_full("9999-12-31 + 1") == "ERR"
    assert process_line_full("0001-01-01 - 0001-01-01") == "0"
    assert process_line_full("0001-01-01 - 0001-01-02") == "-1"
    assert process_line_full("2024-01-01") == "ERR"
    assert process_line_full("2024-01-01 +") == "ERR"
    assert process_line_full("2024-01-01 + 1 2") == "ERR"
    assert process_line_full("weekday 2023-02-29") == "ERR"
    assert process_line_full("weekday") == "ERR"
    assert process_line_full("2024-01-01 * 2") == "ERR"
    assert process_line_full("2024-01-01 + abc") == "ERR"
    assert process_line_full("2024-01-01 + 1.5") == "ERR"
    assert process_line_full("") == "ERR"
    assert process_line_full("2024-01-01  +  2") == "ERR"


def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        out.append(process_line_full(line))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == "__main__":
    main()
