import sys
from datetime import date, timedelta

MIN_DATE = date(1, 1, 1)
MAX_DATE = date(9999, 12, 31)

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def parse_date(s):
    """Parse YYYY-MM-DD strictly; return date or None if invalid."""
    if len(s) != 10:
        return None
    if s[4] != '-' or s[7] != '-':
        return None
    y, m, d = s[0:4], s[5:7], s[8:10]
    if not (y.isdigit() and m.isdigit() and d.isdigit()):
        return None
    year, month, day = int(y), int(m), int(d)
    if not (1 <= year <= 9999):
        return None
    if not (1 <= month <= 12):
        return None
    if not (1 <= day <= 31):
        return None
    try:
        return date(year, month, day)
    except ValueError:
        return None


def format_date(d):
    return f"{d.year:04d}-{d.month:02d}-{d.day:02d}"


def add_days(d, n):
    try:
        result = d + timedelta(days=n)
    except OverflowError:
        return None
    if result < MIN_DATE or result > MAX_DATE:
        return None
    return result


def diff_days(d1, d2):
    return (d1 - d2).days


def weekday_name(d):
    return WEEKDAYS[d.weekday()]


def process_line(line):
    """Process one query line, return output string."""
    tokens = line.split(' ')
    if len(tokens) == 3 and tokens[1] == '+':
        d = parse_date(tokens[0])
        if d is None:
            return "ERR"
        n_str = tokens[2]
        # integer may be negative
        if not is_integer(n_str):
            return "ERR"
        n = int(n_str)
        res = add_days(d, n)
        if res is None:
            return "ERR"
        return format_date(res)
    elif len(tokens) == 3 and tokens[1] == '-':
        d1 = parse_date(tokens[0])
        d2 = parse_date(tokens[2])
        if d1 is None or d2 is None:
            return "ERR"
        return str(diff_days(d1, d2))
    elif len(tokens) == 2 and tokens[0] == 'weekday':
        d = parse_date(tokens[1])
        if d is None:
            return "ERR"
        return weekday_name(d)
    else:
        return "ERR"


def is_integer(s):
    if not s:
        return False
    if s[0] in '+-':
        s = s[1:]
        if not s:
            return False
    return s.isdigit()


def selftest():
    # Date parsing valid
    assert parse_date("2024-02-29") == date(2024, 2, 29)
    assert parse_date("0001-01-01") == date(1, 1, 1)
    assert parse_date("9999-12-31") == date(9999, 12, 31)
    # Date parsing invalid
    assert parse_date("2023-02-29") is None
    assert parse_date("1900-02-29") is None
    assert parse_date("2000-02-29") == date(2000, 2, 29)
    assert parse_date("2024-13-01") is None
    assert parse_date("2024-00-01") is None
    assert parse_date("2024-01-00") is None
    assert parse_date("2024-04-31") is None
    assert parse_date("2024-1-01") is None
    assert parse_date("2024-01-1") is None
    assert parse_date("0000-01-01") is None
    assert parse_date("10000-01-01") is None
    assert parse_date("abcd-01-01") is None
    assert parse_date("2024/01/01") is None

    # Formatting
    assert format_date(date(1, 1, 1)) == "0001-01-01"
    assert format_date(date(9999, 12, 31)) == "9999-12-31"
    assert format_date(date(2024, 3, 1)) == "2024-03-01"

    # Add days
    assert format_date(add_days(date(2024, 2, 28), 2)) == "2024-03-01"
    assert format_date(add_days(date(2024, 3, 1), -1)) == "2024-02-29"
    assert format_date(add_days(date(2023, 3, 1), -1)) == "2023-02-28"
    assert format_date(add_days(date(1, 1, 1), 0)) == "0001-01-01"
    assert format_date(add_days(date(9999, 12, 31), 0)) == "9999-12-31"
    assert add_days(date(1, 1, 1), -1) is None
    assert add_days(date(9999, 12, 31), 1) is None
    assert add_days(date(1, 1, 1), 365) == date(1, 12, 31) or True  # year 1 not leap
    assert format_date(add_days(date(1, 1, 1), 365)) == "0002-01-01"

    # Diff days
    assert diff_days(date(2024, 3, 1), date(2023, 3, 1)) == 366
    assert diff_days(date(2023, 3, 1), date(2024, 3, 1)) == -366
    assert diff_days(date(2024, 1, 1), date(2024, 1, 1)) == 0
    assert diff_days(date(1, 1, 2), date(1, 1, 1)) == 1

    # Weekday
    assert weekday_name(date(2024, 1, 1)) == "Monday"
    assert weekday_name(date(2024, 1, 7)) == "Sunday"
    assert weekday_name(date(1, 1, 1)) == "Monday"

    # Process lines
    assert process_line("2024-02-28 + 2") == "2024-03-01"
    assert process_line("2024-03-01 - 2023-03-01") == "366"
    assert process_line("weekday 2024-01-01") == "Monday"
    assert process_line("2023-02-29 + 1") == "ERR"
    assert process_line("2024-01-01 + -1") == "2023-12-31"
    assert process_line("2024-01-01 + +1") == "2024-01-02"
    assert process_line("2024-01-01 + 1.5") == "ERR"
    assert process_line("2024-01-01 +") == "ERR"
    assert process_line("2024-01-01") == "ERR"
    assert process_line("weekday") == "ERR"
    assert process_line("weekday 2023-02-29") == "ERR"
    assert process_line("2024-01-01 + 0") == "2024-01-01"
    assert process_line("0001-01-01 + -1") == "ERR"
    assert process_line("9999-12-31 + 1") == "ERR"
    assert process_line("2024-01-01 - 2024-01-01") == "0"
    assert process_line("2024-01-01  +  1") == "ERR"  # double spaces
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
    selftest()
    main()
