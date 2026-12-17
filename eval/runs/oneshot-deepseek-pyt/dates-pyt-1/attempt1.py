import sys

# ---------- helpers ----------

def is_leap(y):
    return (y % 4 == 0 and y % 100 != 0) or (y % 400 == 0)

def days_in_month(y, m):
    if m in (1, 3, 5, 7, 8, 10, 12):
        return 31
    if m in (4, 6, 9, 11):
        return 30
    if m == 2:
        return 29 if is_leap(y) else 28
    return 0

def valid_date(y, m, d):
    if y < 1 or y > 9999:
        return False
    if m < 1 or m > 12:
        return False
    if d < 1 or d > days_in_month(y, m):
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

def to_ordinal(y, m, d):
    """Days since 0001-01-01 (which is ordinal 0)."""
    # days in full years before y
    yp = y - 1
    days = yp * 365 + yp // 4 - yp // 100 + yp // 400
    for mm in range(1, m):
        days += days_in_month(y, mm)
    days += d - 1
    return days

def from_ordinal(n):
    """Return (y,m,d) or None if out of range."""
    if n < 0:
        return None
    # max ordinal = to_ordinal(9999,12,31)
    maxn = to_ordinal(9999, 12, 31)
    if n > maxn:
        return None
    # find year by binary search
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

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

def weekday_name(y, m, d):
    # 0001-01-01 is a Monday (proleptic Gregorian)
    n = to_ordinal(y, m, d)
    return WEEKDAYS[n % 7]

def parse_int(s):
    """Strict integer parse: optional '-' then digits."""
    if s == "":
        return None
    if s[0] == '-':
        if len(s) == 1 or not s[1:].isdigit():
            return None
    else:
        if not s.isdigit():
            return None
    try:
        return int(s)
    except ValueError:
        return None

# ---------- query processing ----------

def process(line):
    """Return output string for one line."""
    if line.strip() == "":
        return None
    # tokens separated by single spaces, no leading/trailing spaces
    if line != line.strip():
        return "ERR"
    parts = line.split(' ')
    # reject multiple spaces (split(' ') gives empty parts)
    for p in parts:
        if p == "":
            return "ERR"

    # weekday D
    if parts[0] == "weekday":
        if len(parts) != 2:
            return "ERR"
        dt = parse_date(parts[1])
        if dt is None:
            return "ERR"
        return weekday_name(*dt)

    # D + N  or  D - D2
    if len(parts) != 3:
        return "ERR"
    d1 = parse_date(parts[0])
    if d1 is None:
        return "ERR"
    op = parts[1]
    if op == '+':
        n = parse_int(parts[2])
        if n is None:
            return "ERR"
        res = to_ordinal(*d1) + n
        r = from_ordinal(res)
        if r is None:
            return "ERR"
        return format_date(*r)
    elif op == '-':
        d2 = parse_date(parts[2])
        if d2 is None:
            return "ERR"
        return str(to_ordinal(*d1) - to_ordinal(*d2))
    else:
        return "ERR"

# ---------- selftest ----------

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
    assert days_in_month(2023, 2) == 28
    assert days_in_month(2024, 2) == 29
    assert days_in_month(2024, 4) == 30
    assert days_in_month(2024, 12) == 31

    # date validation
    assert valid_date(2023, 2, 29) is False
    assert valid_date(2024, 2, 29) is True
    assert valid_date(0, 1, 1) is False
    assert valid_date(10000, 1, 1) is False
    assert valid_date(2024, 13, 1) is False
    assert valid_date(2024, 0, 1) is False
    assert valid_date(2024, 1, 0) is False
    assert valid_date(2024, 1, 32) is False

    # parse_date
    assert parse_date("2024-02-29") == (2024, 2, 29)
    assert parse_date("2023-02-29") is None
    assert parse_date("2024-2-01") is None
    assert parse_date("2024-02-01 ") is None
    assert parse_date("abcd-02-01") is None
    assert parse_date("2024/02/01") is None
    assert parse_date("0000-01-01") is None
    assert parse_date("0001-01-01") == (1, 1, 1)

    # ordinal round-trip
    assert to_ordinal(1, 1, 1) == 0
    assert to_ordinal(1, 1, 2) == 1
    assert to_ordinal(1, 2, 1) == 31
    assert to_ordinal(2, 1, 1) == 365
    assert to_ordinal(2024, 3, 1) - to_ordinal(2024, 2, 28) == 2
    assert to_ordinal(2024, 3, 1) - to_ordinal(2023, 3, 1) == 366
    for (y, m, d) in [(1, 1, 1), (1, 12, 31), (4, 2, 29), (100, 3, 1),
                      (400, 2, 29), (9999, 12, 31), (2024, 2, 29)]:
        n = to_ordinal(y, m, d)
        assert from_ordinal(n) == (y, m, d)

    # range limits
    assert from_ordinal(-1) is None
    assert from_ordinal(to_ordinal(9999, 12, 31)) == (9999, 12, 31)
    assert from_ordinal(to_ordinal(9999, 12, 31) + 1) is None

    # weekday
    assert weekday_name(1, 1, 1) == "Monday"
    assert weekday_name(2024, 1, 1) == "Monday"
    assert weekday_name(2024, 2, 28) == "Wednesday"
    assert weekday_name(2024, 2, 29) == "Thursday"
    assert weekday_name(2024, 3, 1) == "Friday"

    # process examples
    assert process("2024-02-28 + 2") == "2024-03-01"
    assert process("2024-03-01 - 2023-03-01") == "366"
    assert process("weekday 2024-01-01") == "Monday"
    assert process("2023-02-29 + 1") == "ERR"

    # process edge cases
    assert process("2024-01-01 - 2024-01-01") == "0"
    assert process("2024-01-01 - 2024-01-02") == "-1"
    assert process("2024-01-01 + 0") == "2024-01-01"
    assert process("2024-01-01 - 1") == "2023-12-31"
    assert process("0001-01-01 - 1") == "ERR"
    assert process("9999-12-31 + 1") == "ERR"
    assert process("2024-01-01 + -1") == "2023-12-31"
    assert process("2024-01-01  +  1") == "ERR"
    assert process("2024-01-01 + 1 ") == "ERR"
    assert process(" 2024-01-01 + 1") == "ERR"
    assert process("2024-01-01 + +1") == "ERR"
    assert process("2024-01-01 + 1.0") == "ERR"
    assert process("2024-01-01 * 1") == "ERR"
    assert process("weekday 2024-13-01") == "ERR"
    assert process("weekday") == "ERR"
    assert process("weekday 2024-01-01 extra") == "ERR"
    assert process("2024-01-01") == "ERR"
    assert process("2024-01-01 +") == "ERR"

# ---------- main ----------

def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == "":
            continue
        r = process(line)
        if r is not None:
            out.append(r)
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")

if __name__ == "__main__":
    selftest()
    main()
