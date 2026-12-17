import sys

MIN_YEAR = 1
MAX_YEAR = 9999
MIN_ORD = 1
MAX_ORD = 3652059  # 9999-12-31

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def is_leap(y):
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)


def days_in_month(y, m):
    if m == 2:
        return 29 if is_leap(y) else 28
    if m in (4, 6, 9, 11):
        return 30
    return 31


def days_before_year(y):
    # days in years [1, y-1]
    yy = y - 1
    return yy * 365 + yy // 4 - yy // 100 + yy // 400


def days_before_month(y, m):
    # cumulative days before month m in year y
    cum = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    d = cum[m - 1]
    if m > 2 and is_leap(y):
        d += 1
    return d


def to_ord(y, m, d):
    return days_before_year(y) + days_before_month(y, m) + d


def from_ord(o):
    # binary search year
    lo, hi = MIN_YEAR, MAX_YEAR
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if days_before_year(mid) < o:
            lo = mid
        else:
            hi = mid - 1
    y = lo
    rem = o - days_before_year(y)
    # find month
    m = 1
    while True:
        dim = days_in_month(y, m)
        if rem <= dim:
            break
        rem -= dim
        m += 1
    return y, m, rem


def parse_date(s):
    if len(s) != 10 or s[4] != '-' or s[7] != '-':
        return None
    ys, ms, ds = s[0:4], s[5:7], s[8:10]
    if not (ys.isdigit() and ms.isdigit() and ds.isdigit()):
        return None
    y, m, d = int(ys), int(ms), int(ds)
    if y < MIN_YEAR or y > MAX_YEAR:
        return None
    if m < 1 or m > 12:
        return None
    if d < 1 or d > days_in_month(y, m):
        return None
    return (y, m, d)


def format_date(y, m, d):
    return f"{y:04d}-{m:02d}-{d:02d}"


def parse_int(s):
    # allow optional leading '-' followed by digits
    if s == "":
        return None
    body = s[1:] if s[0] == '-' else s
    if s[0] == '-' and body == "":
        return None
    if not body.isdigit():
        return None
    return int(s)


def process(line):
    tokens = line.split(' ')
    if any(t == '' for t in tokens):
        return "ERR"
    if len(tokens) == 3 and tokens[1] == '+':
        d = parse_date(tokens[0])
        n = parse_int(tokens[2])
        if d is None or n is None:
            return "ERR"
        o = to_ord(*d) + n
        if o < MIN_ORD or o > MAX_ORD:
            return "ERR"
        return format_date(*from_ord(o))
    if len(tokens) == 3 and tokens[1] == '-':
        d1 = parse_date(tokens[0])
        d2 = parse_date(tokens[2])
        if d1 is None or d2 is None:
            return "ERR"
        return str(to_ord(*d1) - to_ord(*d2))
    if len(tokens) == 2 and tokens[0] == 'weekday':
        d = parse_date(tokens[1])
        if d is None:
            return "ERR"
        o = to_ord(*d)
        # 0001-01-01 is a Monday
        return WEEKDAYS[(o - 1) % 7]
    return "ERR"


def selftest():
    # leap year rules
    assert is_leap(2000) is True
    assert is_leap(1900) is False
    assert is_leap(2024) is True
    assert is_leap(2023) is False
    assert days_in_month(2024, 2) == 29
    assert days_in_month(2023, 2) == 28
    assert days_in_month(1900, 2) == 28
    assert days_in_month(2000, 2) == 29

    # ordinal conversion round-trip
    assert to_ord(1, 1, 1) == 1
    assert to_ord(9999, 12, 31) == MAX_ORD
    for y, m, d in [(1, 1, 1), (4, 2, 29), (2024, 2, 29), (9999, 12, 31), (1600, 3, 1)]:
        assert from_ord(to_ord(y, m, d)) == (y, m, d)

    # date parsing
    assert parse_date("2024-02-29") == (2024, 2, 29)
    assert parse_date("2023-02-29") is None
    assert parse_date("2024-13-01") is None
    assert parse_date("2024-00-10") is None
    assert parse_date("0000-01-01") is None
    assert parse_date("10000-01-01") is None
    assert parse_date("2024-1-01") is None
    assert parse_date("2024-01-1") is None
    assert parse_date("2024/01/01") is None

    # integer parsing
    assert parse_int("5") == 5
    assert parse_int("-5") == -5
    assert parse_int("+5") is None
    assert parse_int("") is None
    assert parse_int("-") is None
    assert parse_int("1.5") is None

    # addition
    assert process("2024-02-28 + 2") == "2024-03-01"
    assert process("2024-03-01 + 1") == "2024-03-02"
    assert process("2024-02-29 + 1") == "2024-03-01"
    assert process("2023-12-31 + 1") == "2024-01-01"
    assert process("2024-01-01 + -1") == "2023-12-31"
    assert process("0001-01-01 + 0") == "0001-01-01"
    assert process("0001-01-01 + -1") == "ERR"
    assert process("9999-12-31 + 1") == "ERR"
    assert process("9999-12-31 + 0") == "9999-12-31"

    # subtraction
    assert process("2024-03-01 - 2023-03-01") == "366"
    assert process("2023-03-01 - 2024-03-01") == "-366"
    assert process("2024-01-01 - 2024-01-01") == "0"
    assert process("0001-01-01 - 9999-12-31") == str(1 - MAX_ORD)

    # weekday
    assert process("weekday 2024-01-01") == "Monday"
    assert process("weekday 0001-01-01") == "Monday"
    assert process("weekday 2024-01-07") == "Sunday"
    assert process("weekday 2024-02-29") == "Thursday"

    # malformed
    assert process("2024-01-01 + 1 ") == "ERR"
    assert process(" 2024-01-01 + 1") == "ERR"
    assert process("2024-01-01+1") == "ERR"
    assert process("2024-01-01 +") == "ERR"
    assert process("2024-01-01 * 1") == "ERR"
    assert process("weekday") == "ERR"
    assert process("weekday 2024-01-01 extra") == "ERR"
    assert process("2024-02-30 + 1") == "ERR"


def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        out.append(process(line))
    sys.stdout.write('\n'.join(out) + ('\n' if out else ''))


if __name__ == "__main__":
    main()
