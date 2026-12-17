import sys

MIN_YEAR = 1
MAX_YEAR = 9999

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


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


def parse_date(s):
    """Return (y,m,d) or None if malformed/invalid."""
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


def format_date(y, m, d):
    return f"{y:04d}-{m:02d}-{d:02d}"


def to_ordinal(y, m, d):
    """Days since 0001-01-01 (which is ordinal 0)."""
    # days before year y
    y1 = y - 1
    days = y1 * 365 + y1 // 4 - y1 // 100 + y1 // 400
    for mm in range(1, m):
        days += days_in_month(y, mm)
    days += d - 1
    return days


def from_ordinal(n):
    """Inverse of to_ordinal. Return (y,m,d) or None if out of range."""
    if n < 0:
        return None
    # Find year by estimation then adjust
    y = (n // 146097) * 400 + 1
    # remaining days from start of year y
    # compute ordinal of 0001-01-01 of year y
    def ord_year(yy):
        y1 = yy - 1
        return y1 * 365 + y1 // 4 - y1 // 100 + y1 // 400

    oy = ord_year(y)
    while oy > n:
        y -= 1
        oy = ord_year(y)
    # advance years
    while True:
        oy_next = ord_year(y + 1)
        if oy_next <= n:
            y += 1
            oy = oy_next
        else:
            break
    if y > MAX_YEAR:
        return None
    rem = n - oy
    m = 1
    while True:
        dim = days_in_month(y, m)
        if rem < dim:
            break
        rem -= dim
        m += 1
        if m > 12:
            return None
    d = rem + 1
    return (y, m, d)


def weekday_name(y, m, d):
    # 0001-01-01 is a Monday
    n = to_ordinal(y, m, d)
    return WEEKDAYS[n % 7]


def process(line):
    parts = line.split(' ')
    if len(parts) == 3:
        a, op, b = parts
        if op == '+':
            dt = parse_date(a)
            if dt is None:
                return "ERR"
            if not is_int_str(b):
                return "ERR"
            n = int(b)
            o = to_ordinal(*dt)
            res = o + n
            r = from_ordinal(res)
            if r is None:
                return "ERR"
            return format_date(*r)
        elif op == '-':
            d1 = parse_date(a)
            d2 = parse_date(b)
            if d1 is None or d2 is None:
                return "ERR"
            return str(to_ordinal(*d1) - to_ordinal(*d2))
        else:
            return "ERR"
    elif len(parts) == 2:
        kw, a = parts
        if kw != "weekday":
            return "ERR"
        dt = parse_date(a)
        if dt is None:
            return "ERR"
        return weekday_name(*dt)
    else:
        return "ERR"


def is_int_str(s):
    if not s:
        return False
    if s[0] in '+-':
        return len(s) > 1 and s[1:].isdigit()
    return s.isdigit()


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
    assert valid_date(2023, 1, 32) is False

    # parse
    assert parse_date("2024-02-29") == (2024, 2, 29)
    assert parse_date("2023-02-29") is None
    assert parse_date("2024-2-29") is None
    assert parse_date("2024-02-29x") is None
    assert parse_date("0001-01-01") == (1, 1, 1)
    assert parse_date("9999-12-31") == (9999, 12, 31)

    # ordinal round trip
    assert to_ordinal(1, 1, 1) == 0
    assert to_ordinal(1, 1, 2) == 1
    assert to_ordinal(1, 2, 1) == 31
    assert to_ordinal(2, 1, 1) == 365
    assert to_ordinal(5, 1, 1) == 365 * 4 + 1  # 4 years incl leap 4
    assert to_ordinal(2024, 2, 28) == to_ordinal(2024, 3, 1) - 2
    for (y, m, d) in [(1, 1, 1), (2024, 2, 29), (9999, 12, 31), (1900, 3, 1), (2000, 2, 29)]:
        assert from_ordinal(to_ordinal(y, m, d)) == (y, m, d)

    # weekday: 2024-01-01 is Monday
    assert weekday_name(2024, 1, 1) == "Monday"
    assert weekday_name(1, 1, 1) == "Monday"
    assert weekday_name(2024, 1, 2) == "Tuesday"
    assert weekday_name(2024, 1, 7) == "Sunday"

    # process examples
    assert process("2024-02-28 + 2") == "2024-03-01"
    assert process("2024-03-01 - 2023-03-01") == "366"
    assert process("weekday 2024-01-01") == "Monday"
    assert process("2023-02-29 + 1") == "ERR"

    # negative addition
    assert process("2024-03-01 + -1") == "2024-02-29"
    assert process("2024-01-01 + -1") == "ERR"  # out of range
    assert process("0001-01-01 + -1") == "ERR"
    assert process("9999-12-31 + 1") == "ERR"
    assert process("0001-01-01 + 0") == "0001-01-01"
    assert process("9999-12-31 + 0") == "9999-12-31"

    # subtraction
    assert process("2023-03-01 - 2024-03-01") == "-366"
    assert process("2024-03-01 - 2024-03-01") == "0"

    # malformed
    assert process("2024-02-28+2") == "ERR"
    assert process("2024-02-28 +  2") == "ERR"
    assert process("2024-02-28 * 2") == "ERR"
    assert process("weekday") == "ERR"
    assert process("weekday 2024-01-01 extra") == "ERR"
    assert process("2024-02-28 + abc") == "ERR"
    assert process("") == "ERR"
    assert process("2024-02-28 + 2 ") == "ERR"

    # is_int_str
    assert is_int_str("5") is True
    assert is_int_str("-5") is True
    assert is_int_str("+5") is True
    assert is_int_str("") is False
    assert is_int_str("-") is False
    assert is_int_str("1a") is False


def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        out.append(process(line))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == "__main__":
    main()
