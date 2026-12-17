import sys

MIN_Y, MAX_Y = 1, 9999

def is_leap(y):
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)

def days_in_month(y, m):
    if m == 2:
        return 29 if is_leap(y) else 28
    if m in (4, 6, 9, 11):
        return 30
    return 31

def valid_date(y, m, d):
    if not (MIN_Y <= y <= MAX_Y):
        return False
    if not (1 <= m <= 12):
        return False
    if not (1 <= d <= days_in_month(y, m)):
        return False
    return True

def to_days(y, m, d):
    # days since 0001-01-01
    total = 0
    # full years
    y_prev = y - 1
    total += y_prev * 365 + y_prev // 4 - y_prev // 100 + y_prev // 400
    for mm in range(1, m):
        total += days_in_month(y, mm)
    total += d - 1
    return total

def from_days(n):
    # n = days since 0001-01-01
    # binary search year
    lo, hi = MIN_Y, MAX_Y
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if to_days(mid, 1, 1) <= n:
            lo = mid
        else:
            hi = mid - 1
    y = lo
    rem = n - to_days(y, 1, 1)
    m = 1
    while rem >= days_in_month(y, m):
        rem -= days_in_month(y, m)
        m += 1
    d = rem + 1
    return y, m, d

def parse_date(s):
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

def fmt_date(y, m, d):
    return f"{y:04d}-{m:02d}-{d:02d}"

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

def weekday_name(y, m, d):
    # 0001-01-01 is Monday
    n = to_days(y, m, d)
    return WEEKDAYS[n % 7]

def process_line(line):
    parts = line.split(' ')
    if len(parts) == 3:
        a, op, b = parts
        if op == '+':
            d = parse_date(a)
            if d is None:
                return "ERR"
            # parse integer b
            bb = b
            neg = False
            if bb.startswith('-'):
                neg = True
                bb = bb[1:]
            if not bb.isdigit() or bb == '':
                return "ERR"
            n = int(b)
            base = to_days(*d)
            res = base + n
            if res < 0 or res > to_days(MAX_Y, 12, 31):
                return "ERR"
            return fmt_date(*from_days(res))
        elif op == '-':
            d1 = parse_date(a)
            d2 = parse_date(b)
            if d1 is None or d2 is None:
                return "ERR"
            return str(to_days(*d1) - to_days(*d2))
        else:
            return "ERR"
    elif len(parts) == 2:
        a, b = parts
        if a == 'weekday':
            d = parse_date(b)
            if d is None:
                return "ERR"
            return weekday_name(*d)
        return "ERR"
    else:
        return "ERR"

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
    assert days_in_month(2024, 4) == 30
    assert days_in_month(2024, 1) == 31
    # validity
    assert valid_date(2023, 2, 29) is False
    assert valid_date(2024, 2, 29) is True
    assert valid_date(0, 1, 1) is False
    assert valid_date(10000, 1, 1) is False
    assert valid_date(2024, 13, 1) is False
    assert valid_date(2024, 0, 1) is False
    assert valid_date(2024, 1, 0) is False
    assert valid_date(2024, 1, 32) is False
    # to_days / from_days roundtrip
    assert to_days(1, 1, 1) == 0
    assert to_days(1, 1, 2) == 1
    assert to_days(1, 3, 1) == 59  # 31+28
    assert to_days(1, 3, 1) == 31 + 28
    assert to_days(2024, 3, 1) - to_days(2024, 2, 28) == 2
    assert from_days(0) == (1, 1, 1)
    assert from_days(1) == (1, 1, 2)
    assert from_days(59) == (1, 3, 1)
    assert from_days(to_days(9999, 12, 31)) == (9999, 12, 31)
    # weekday: 0001-01-01 is Monday
    assert weekday_name(1, 1, 1) == "Monday"
    assert weekday_name(2024, 1, 1) == "Monday"
    # example checks
    assert process_line("2024-02-28 + 2") == "2024-03-01"
    assert process_line("2024-03-01 - 2023-03-01") == "366"
    assert process_line("weekday 2024-01-01") == "Monday"
    assert process_line("2023-02-29 + 1") == "ERR"
    # negative shift
    assert process_line("2024-03-01 + -1") == "2024-02-29"
    assert process_line("0001-01-01 + -1") == "ERR"
    assert process_line("9999-12-31 + 1") == "ERR"
    # subtraction negative
    assert process_line("2023-03-01 - 2024-03-01") == "-366"
    # malformed
    assert process_line("2024-02-28 + x") == "ERR"
    assert process_line("2024-2-28 + 1") == "ERR"
    assert process_line("2024-02-28  1") == "ERR"
    assert process_line("weekday 2023-02-29") == "ERR"

def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        out.append(process_line(line))
    sys.stdout.write('\n'.join(out) + ('\n' if out else ''))

if __name__ == "__main__":
    main()
