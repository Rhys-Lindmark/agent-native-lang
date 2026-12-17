import sys

MIN_YEAR = 1
MAX_YEAR = 9999

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# Days in month, non-leap
MONTH_DAYS = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


def is_leap(y):
    return (y % 4 == 0 and y % 100 != 0) or (y % 400 == 0)


def days_in_month(y, m):
    if m == 2:
        return 29 if is_leap(y) else 28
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
    # exact format YYYY-MM-DD, digits only
    if len(s) != 10:
        return None
    if s[4] != '-' or s[7] != '-':
        return None
    parts = (s[0:4], s[5:7], s[8:10])
    for p in parts:
        if not p.isdigit():
            return None
    y, m, d = int(parts[0]), int(parts[1]), int(parts[2])
    if not valid_date(y, m, d):
        return None
    return (y, m, d)


def format_date(y, m, d):
    return f"{y:04d}-{m:02d}-{d:02d}"


# Use a day-number system based on proleptic Gregorian calendar.
# Day 0 = 0001-01-01 (Monday).
def to_daynum(y, m, d):
    # days before year y
    yp = y - 1
    days = yp * 365 + yp // 4 - yp // 100 + yp // 400
    for mm in range(1, m):
        days += days_in_month(y, mm)
    days += d - 1
    return days


def from_daynum(n):
    # n >= 0, find year
    # estimate
    y = 1 + (n * 400) // 146097
    while True:
        start = to_daynum(y, 1, 1)
        if start > n:
            y -= 1
            continue
        if y + 1 <= MAX_YEAR + 1:
            next_start = to_daynum(y + 1, 1, 1) if y + 1 <= MAX_YEAR else to_daynum(MAX_YEAR, 12, 31) + 1
        else:
            next_start = start + 366  # rough, shouldn't happen for valid range
        if n < next_start:
            break
        y += 1
    rem = n - to_daynum(y, 1, 1)
    m = 1
    while rem >= days_in_month(y, m):
        rem -= days_in_month(y, m)
        m += 1
    d = rem + 1
    return (y, m, d)


def daynum_in_range(n):
    lo = to_daynum(MIN_YEAR, 1, 1)
    hi = to_daynum(MAX_YEAR, 12, 31)
    return lo <= n <= hi


def weekday_of(y, m, d):
    # 0001-01-01 is Monday => daynum 0 -> Monday
    return WEEKDAYS[to_daynum(y, m, d) % 7]


def process_line(line):
    tokens = line.split(' ')
    if len(tokens) != 3:
        return "ERR"
    a, op, b = tokens
    if op == '+' or op == '-':
        d1 = parse_date(a)
        if d1 is None:
            return "ERR"
        # b must be integer (may be negative)
        # integer format: optional sign then digits
        if len(b) == 0:
            return "ERR"
        s = b
        if s[0] in '+-':
            s2 = s[1:]
        else:
            s2 = s
        if len(s2) == 0 or not s2.isdigit():
            return "ERR"
        try:
            n = int(b)
        except ValueError:
            return "ERR"
        if op == '+':
            target = to_daynum(*d1) + n
            if not daynum_in_range(target):
                return "ERR"
            y, m, dd = from_daynum(target)
            return format_date(y, m, dd)
        else:
            # D - N : N days before D
            target = to_daynum(*d1) - n
            if not daynum_in_range(target):
                return "ERR"
            y, m, dd = from_daynum(target)
            return format_date(y, m, dd)
    elif a == 'weekday':
        # tokens: weekday, D, ??? -- but len is 3, so actually a='weekday', op=D, b=???
        pass
    return "ERR"


def process_line_full(line):
    tokens = line.split(' ')
    if len(tokens) == 3:
        a, op, b = tokens
        if op in ('+', '-'):
            d1 = parse_date(a)
            if d1 is None:
                return "ERR"
            s = b
            if s and s[0] in '+-':
                s2 = s[1:]
            else:
                s2 = s
            if not s2 or not s2.isdigit():
                return "ERR"
            try:
                n = int(b)
            except ValueError:
                return "ERR"
            base = to_daynum(*d1)
            if op == '+':
                target = base + n
            else:
                target = base - n
            if not daynum_in_range(target):
                return "ERR"
            y, m, dd = from_daynum(target)
            return format_date(y, m, dd)
        elif op == '-':
            pass
    # Handle: D1 - D2  (a is date, op '-', b is date)
    if len(tokens) == 3:
        a, op, b = tokens
        if op == '-':
            d1 = parse_date(a)
            d2 = parse_date(b)
            if d1 is None or d2 is None:
                return "ERR"
            return str(to_daynum(*d1) - to_daynum(*d2))
    # Handle: weekday D  (tokens must be ['weekday', D, ...] -- but split gives 2 tokens)
    parts = line.split(' ')
    if len(parts) == 2:
        if parts[0] == 'weekday':
            d = parse_date(parts[1])
            if d is None:
                return "ERR"
            return weekday_of(*d)
    return "ERR"


def solve_line(line):
    tokens = line.split(' ')
    if len(tokens) == 3:
        a, op, b = tokens
        if op == '+':
            d1 = parse_date(a)
            if d1 is None:
                return "ERR"
            s = b
            s2 = s[1:] if s and s[0] in '+-' else s
            if not s2 or not s2.isdigit():
                return "ERR"
            n = int(b)
            target = to_daynum(*d1) + n
            if not daynum_in_range(target):
                return "ERR"
            return format_date(*from_daynum(target))
        elif op == '-':
            d1 = parse_date(a)
            if d1 is None:
                return "ERR"
            d2 = parse_date(b)
            if d2 is not None:
                return str(to_daynum(*d1) - to_daynum(*d2))
            # else treat as D - N
            s = b
            s2 = s[1:] if s and s[0] in '+-' else s
            if not s2 or not s2.isdigit():
                return "ERR"
            n = int(b)
            target = to_daynum(*d1) - n
            if not daynum_in_range(target):
                return "ERR"
            return format_date(*from_daynum(target))
        else:
            return "ERR"
    elif len(tokens) == 2:
        if tokens[0] == 'weekday':
            d = parse_date(tokens[1])
            if d is None:
                return "ERR"
            return weekday_of(*d)
        return "ERR"
    else:
        return "ERR"


def selftest():
    # Rule: leap year rules
    assert is_leap(2000) is True
    assert is_leap(1900) is False
    assert is_leap(2024) is True
    assert is_leap(2023) is False
    assert is_leap(1) is False
    assert is_leap(4) is True
    assert is_leap(100) is False
    assert is_leap(400) is True

    # Rule: valid dates
    assert valid_date(2024, 2, 29) is True
    assert valid_date(2023, 2, 29) is False
    assert valid_date(2024, 4, 31) is False
    assert valid_date(2024, 12, 31) is True
    assert valid_date(1, 1, 1) is True
    assert valid_date(9999, 12, 31) is True
    assert valid_date(0, 1, 1) is False
    assert valid_date(10000, 1, 1) is False
    assert valid_date(2024, 13, 1) is False
    assert valid_date(2024, 0, 1) is False
    assert valid_date(2024, 1, 0) is False

    # Rule: parse_date exact format
    assert parse_date("2024-02-28") == (2024, 2, 28)
    assert parse_date("2023-02-29") is None
    assert parse_date("2024-2-28") is None
    assert parse_date("2024-02-8") is None
    assert parse_date("2024/02/28") is None
    assert parse_date("abcd-ef-gh") is None
    assert parse_date(" 2024-02-28") is None

    # Rule: day numbers
    assert to_daynum(1, 1, 1) == 0
    assert to_daynum(1, 1, 2) == 1
    assert to_daynum(1, 2, 1) == 31
    assert to_daynum(2, 1, 1) == 365
    assert to_daynum(5, 1, 1) == 365 * 4 + 1  # 0004 leap
    assert to_daynum(2024, 1, 1) - to_daynum(2023, 1, 1) == 365
    assert to_daynum(2025, 1, 1) - to_daynum(2024, 1, 1) == 366

    # Rule: round-trip
    for y, m, d in [(1, 1, 1), (2024, 2, 29), (9999, 12, 31), (2000, 1, 1), (1900, 3, 1)]:
        n = to_daynum(y, m, d)
        assert from_daynum(n) == (y, m, d)

    # Rule: weekday of 0001-01-01 is Monday
    assert weekday_of(1, 1, 1) == "Monday"
    assert weekday_of(2024, 1, 1) == "Monday"
    assert weekday_of(2024, 1, 2) == "Tuesday"
    assert weekday_of(2024, 1, 7) == "Sunday"

    # Rule: range
    lo = to_daynum(1, 1, 1)
    hi = to_daynum(9999, 12, 31)
    assert daynum_in_range(lo) is True
    assert daynum_in_range(hi) is True
    assert daynum_in_range(lo - 1) is False
    assert daynum_in_range(hi + 1) is False

    # Rule: solve examples
    assert solve_line("2024-02-28 + 2") == "2024-03-01"
    assert solve_line("2024-03-01 - 2023-03-01") == "366"
    assert solve_line("weekday 2024-01-01") == "Monday"
    assert solve_line("2023-02-29 + 1") == "ERR"

    # Rule: negative N
    assert solve_line("2024-03-01 + -1") == "2024-02-29"
    assert solve_line("2024-03-01 + -2") == "2024-02-28"
    assert solve_line("2024-01-01 + -1") == "ERR"
    assert solve_line("9999-12-31 + 1") == "ERR"
    assert solve_line("0001-01-01 + -1") == "ERR"
    assert solve_line("0001-01-01 + 0") == "0001-01-01"
    assert solve_line("9999-12-31 + 0") == "9999-12-31"

    # Rule: D - N form
    assert solve_line("2024-03-01 - 1") == "2024-02-29"
    assert solve_line("2024-03-01 - -1") == "2024-03-02"

    # Rule: malformed lines
    assert solve_line("2024-02-28 +") == "ERR"
    assert solve_line("2024-02-28 + 2 3") == "ERR"
    assert solve_line("2024-02-28 * 2") == "ERR"
    assert solve_line("weekday") == "ERR"
    assert solve_line("weekday 2024-13-01") == "ERR"
    assert solve_line("") == "ERR"
    assert solve_line("2024-02-28 + abc") == "ERR"
    assert solve_line("2024-02-28 + 2.5") == "ERR"
    assert solve_line("2024-02-28 + +2") == "2024-03-01"
    assert solve_line("2024-02-28 + 002") == "2024-03-01"

    # Rule: D1 - D2 negative
    assert solve_line("2023-03-01 - 2024-03-01") == "-366"
    assert solve_line("2024-01-01 - 2024-01-01") == "0"


def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        out.append(solve_line(line))
    sys.stdout.write('\n'.join(out) + ('\n' if out else ''))


if __name__ == "__main__":
    main()
