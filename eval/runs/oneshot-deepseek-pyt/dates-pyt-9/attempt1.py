import sys
from datetime import date, timedelta

MIN = date(1, 1, 1)
MAX = date(9999, 12, 31)
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

def parse_date(s):
    # exactly YYYY-MM-DD, 4-digit year, 2-digit month/day
    if len(s) != 10 or s[4] != '-' or s[7] != '-':
        return None
    y, m, d = s[:4], s[5:7], s[8:10]
    if not (y.isdigit() and m.isdigit() and d.isdigit()):
        return None
    try:
        dt = date(int(y), int(m), int(d))
    except ValueError:
        return None
    # ensure round-trip exactness (e.g. leading zeros preserved, no weirdness)
    if dt.year < 1 or dt.year > 9999:
        return None
    return dt

def fmt(dt):
    return f"{dt.year:04d}-{dt.month:02d}-{dt.day:02d}"

def in_range(dt):
    return MIN <= dt <= MAX

def parse_int(s):
    # integer token, optional leading '-' or '+', digits only
    if s == '':
        return None
    i = 0
    if s[0] in '+-':
        i = 1
        if len(s) == 1:
            return None
    for c in s[i:]:
        if not ('0' <= c <= '9'):
            return None
    try:
        return int(s)
    except ValueError:
        return None

def process_line(line):
    tokens = line.split(' ')
    # tokens separated by single spaces; reject empty tokens (double spaces etc.)
    if any(t == '' for t in tokens):
        return "ERR"
    if len(tokens) == 3 and tokens[1] == '+':
        d = parse_date(tokens[0])
        n = parse_int(tokens[2])
        if d is None or n is None:
            return "ERR"
        try:
            res = d + timedelta(days=n)
        except OverflowError:
            return "ERR"
        if not in_range(res):
            return "ERR"
        return fmt(res)
    if len(tokens) == 3 and tokens[1] == '-':
        d1 = parse_date(tokens[0])
        d2 = parse_date(tokens[2])
        if d1 is None or d2 is None:
            return "ERR"
        return str((d1 - d2).days)
    if len(tokens) == 2 and tokens[0] == 'weekday':
        d = parse_date(tokens[1])
        if d is None:
            return "ERR"
        return WEEKDAYS[d.weekday()]
    return "ERR"

def selftest():
    # date parsing
    assert parse_date("2024-02-29") == date(2024, 2, 29)
    assert parse_date("2023-02-29") is None
    assert parse_date("0000-01-01") is None
    assert parse_date("10000-01-01") is None
    assert parse_date("2024-2-01") is None
    assert parse_date("2024-02-1") is None
    assert parse_date("2024/02/01") is None
    assert parse_date("2024-13-01") is None
    assert parse_date("2024-00-01") is None
    assert parse_date("2024-01-00") is None
    assert parse_date("2024-01-32") is None
    assert parse_date("abcd-01-01") is None
    assert parse_date("2024-01-01x") is None
    assert parse_date(" 2024-01-01") is None

    # integer parsing
    assert parse_int("5") == 5
    assert parse_int("-5") == -5
    assert parse_int("+5") == 5
    assert parse_int("") is None
    assert parse_int("-") is None
    assert parse_int("+") is None
    assert parse_int("5a") is None
    assert parse_int(" 5") is None
    assert parse_int("1.0") is None

    # leap year rules
    assert parse_date("2000-02-29") is not None
    assert parse_date("1900-02-29") is None
    assert parse_date("2100-02-29") is None
    assert parse_date("1600-02-29") is not None

    # addition
    assert process_line("2024-02-28 + 2") == "2024-03-01"
    assert process_line("2024-02-28 + 1") == "2024-02-29"
    assert process_line("2024-03-01 + -1") == "2024-02-29"
    assert process_line("0001-01-01 + 0") == "0001-01-01"
    assert process_line("0001-01-01 + -1") == "ERR"
    assert process_line("9999-12-31 + 1") == "ERR"
    assert process_line("9999-12-31 + 0") == "9999-12-31"
    assert process_line("2024-01-01 + 366") == "2025-01-01"
    assert process_line("2023-01-01 + 365") == "2024-01-01"
    assert process_line("2024-01-01 + 365") == "2024-12-31"

    # subtraction
    assert process_line("2024-03-01 - 2023-03-01") == "366"
    assert process_line("2023-03-01 - 2024-03-01") == "-366"
    assert process_line("2024-01-01 - 2024-01-01") == "0"
    assert process_line("0001-01-01 - 0001-01-01") == "0"
    assert process_line("9999-12-31 - 0001-01-01") == "3652058"

    # weekday
    assert process_line("weekday 2024-01-01") == "Monday"
    assert process_line("weekday 2023-12-31") == "Sunday"
    assert process_line("weekday 0001-01-01") == "Monday"
    assert process_line("weekday 2023-02-29") == "ERR"

    # malformed lines
    assert process_line("2024-02-28+2") == "ERR"
    assert process_line("2024-02-28  + 2") == "ERR"
    assert process_line("2024-02-28 + 2 extra") == "ERR"
    assert process_line("2024-02-28 * 2") == "ERR"
    assert process_line("weekday") == "ERR"
    assert process_line("weekday 2024-01-01 extra") == "ERR"
    assert process_line("") == "ERR"
    assert process_line("2024-02-28 - ") == "ERR"
    assert process_line(" 2024-02-28 + 2") == "ERR"

if __name__ == "__main__":
    selftest()
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        out.append(process_line(line))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')
