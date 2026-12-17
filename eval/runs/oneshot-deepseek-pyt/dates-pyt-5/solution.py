import sys

# --- Date utilities ---

def is_leap(y):
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)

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

def parse_int(s):
    """Parse an integer token: optional '-' then digits."""
    if not s:
        return None
    if s[0] == '-':
        body = s[1:]
        if not body.isdigit():
            return None
        return -int(body)
    if not s.isdigit():
        return None
    return int(s)

def to_ordinal(y, m, d):
    """Days since 0001-01-01 (which is ordinal 0)."""
    # Days before year y
    y1 = y - 1
    days = y1 * 365 + y1 // 4 - y1 // 100 + y1 // 400
    # Days before month m
    for mm in range(1, m):
        days += days_in_month(y, mm)
    days += d - 1
    return days

def from_ordinal(n):
    """Convert ordinal back to (y,m,d). Assumes valid range."""
    # Estimate year
    y = 1
    # Binary search or direct computation
    # 400-year cycle = 146097 days
    cycles = n // 146097
    rem = n % 146097
    y = cycles * 400 + 1
    # Now find year within 400-year cycle
    while True:
        yd = 366 if is_leap(y) else 365
        if rem < yd:
            break
        rem -= yd
        y += 1
    # Find month
    m = 1
    while True:
        md = days_in_month(y, m)
        if rem < md:
            break
        rem -= md
        m += 1
    d = rem + 1
    return (y, m, d)

def format_date(y, m, d):
    return f"{y:04d}-{m:02d}-{d:02d}"

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

def weekday_name(y, m, d):
    # 0001-01-01 is Monday (proleptic Gregorian)
    n = to_ordinal(y, m, d)
    return WEEKDAYS[n % 7]

MIN_ORD = 0
MAX_ORD = to_ordinal(9999, 12, 31)

def process_line(line):
    tokens = line.split(' ')
    # Must be exactly 3 tokens separated by single spaces
    if len(tokens) != 3:
        return "ERR"
    a, op, b = tokens
    if op == '+':
        date = parse_date(a)
        n = parse_int(b)
        if date is None or n is None:
            return "ERR"
        res = to_ordinal(*date) + n
        if res < MIN_ORD or res > MAX_ORD:
            return "ERR"
        return format_date(*from_ordinal(res))
    elif op == '-':
        d1 = parse_date(a)
        d2 = parse_date(b)
        if d1 is None or d2 is None:
            return "ERR"
        return str(to_ordinal(*d1) - to_ordinal(*d2))
    elif op == 'weekday':
        # tokens: "weekday" "D" ... wait, format is "weekday D" which is 2 tokens
        return "ERR"
    return "ERR"

def process_line_full(line):
    # Handle both "D + N", "D1 - D2", "weekday D"
    tokens = line.split(' ')
    if len(tokens) == 2 and tokens[0] == 'weekday':
        date = parse_date(tokens[1])
        if date is None:
            return "ERR"
        return weekday_name(*date)
    if len(tokens) != 3:
        return "ERR"
    a, op, b = tokens
    if op == '+':
        date = parse_date(a)
        n = parse_int(b)
        if date is None or n is None:
            return "ERR"
        res = to_ordinal(*date) + n
        if res < MIN_ORD or res > MAX_ORD:
            return "ERR"
        return format_date(*from_ordinal(res))
    elif op == '-':
        d1 = parse_date(a)
        d2 = parse_date(b)
        if d1 is None or d2 is None:
            return "ERR"
        return str(to_ordinal(*d1) - to_ordinal(*d2))
    return "ERR"

def selftest():
    # Leap year rules
    assert is_leap(2000) is True
    assert is_leap(1900) is False
    assert is_leap(2024) is True
    assert is_leap(2023) is False
    assert is_leap(1600) is True
    assert is_leap(1700) is False

    # days_in_month
    assert days_in_month(2024, 2) == 29
    assert days_in_month(2023, 2) == 28
    assert days_in_month(2024, 4) == 30
    assert days_in_month(2024, 1) == 31
    assert days_in_month(2024, 12) == 31

    # valid_date
    assert valid_date(2024, 2, 29) is True
    assert valid_date(2023, 2, 29) is False
    assert valid_date(2024, 13, 1) is False
    assert valid_date(2024, 0, 1) is False
    assert valid_date(0, 1, 1) is False
    assert valid_date(10000, 1, 1) is False
    assert valid_date(2024, 4, 31) is False
    assert valid_date(2024, 4, 30) is True

    # parse_date
    assert parse_date("2024-02-28") == (2024, 2, 28)
    assert parse_date("2023-02-29") is None
    assert parse_date("2024-2-28") is None
    assert parse_date("2024-02-28 ") is None
    assert parse_date("2024/02/28") is None
    assert parse_date("0001-01-01") == (1, 1, 1)
    assert parse_date("9999-12-31") == (9999, 12, 31)
    assert parse_date("0000-01-01") is None

    # parse_int
    assert parse_int("0") == 0
    assert parse_int("5") == 5
    assert parse_int("-5") == -5
    assert parse_int("") is None
    assert parse_int("-") is None
    assert parse_int("+5") is None
    assert parse_int("5.0") is None

    # to_ordinal / from_ordinal roundtrip
    assert to_ordinal(1, 1, 1) == 0
    assert to_ordinal(1, 1, 2) == 1
    assert to_ordinal(1, 2, 1) == 31
    assert to_ordinal(2, 1, 1) == 365
    assert to_ordinal(2024, 3, 1) - to_ordinal(2023, 3, 1) == 366
    for (y, m, d) in [(1, 1, 1), (2024, 2, 29), (9999, 12, 31), (2000, 3, 1), (1900, 3, 1)]:
        assert from_ordinal(to_ordinal(y, m, d)) == (y, m, d)

    # weekday: 0001-01-01 is Monday
    assert weekday_name(1, 1, 1) == "Monday"
    assert weekday_name(2024, 1, 1) == "Monday"
    assert weekday_name(2024, 3, 1) == "Friday"

    # process_line_full
    assert process_line_full("2024-02-28 + 2") == "2024-03-01"
    assert process_line_full("2024-03-01 - 2023-03-01") == "366"
    assert process_line_full("weekday 2024-01-01") == "Monday"
    assert process_line_full("2023-02-29 + 1") == "ERR"
    assert process_line_full("2024-01-01 + 0") == "2024-01-01"
    assert process_line_full("2024-01-01 - 2024-01-01") == "0"
    assert process_line_full("0001-01-01 - 1") == "ERR"
    assert process_line_full("9999-12-31 + 1") == "ERR"
    assert process_line_full("9999-12-31 + 0") == "9999-12-31"
    assert process_line_full("0001-01-01 + 0") == "0001-01-01"
    assert process_line_full("2024-01-01  + 1") == "ERR"
    assert process_line_full("2024-01-01 +  1") == "ERR"
    assert process_line_full("weekday  2024-01-01") == "ERR"
    assert process_line_full("2024-01-01") == "ERR"
    assert process_line_full("2024-01-01 + 1 + 1") == "ERR"
    assert process_line_full("2024-01-01 * 1") == "ERR"
    assert process_line_full("2024-01-01 - 2024-01-02") == "-1"

def main():
    data = sys.stdin.read()
    out = []
    for line in data.split('\n'):
        if line.strip() == '':
            continue
        out.append(process_line_full(line))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')

if __name__ == "__main__":
    main()
