import sys
import re
import datetime


def is_date_token(s):
    if len(s) != 10:
        return False
    if s[4] != '-' or s[7] != '-':
        return False
    if not (s[:4].isdigit() and s[5:7].isdigit() and s[8:10].isdigit()):
        return False
    return True


def parse_date(s):
    if not is_date_token(s):
        raise ValueError('bad format')
    y = int(s[:4])
    m = int(s[5:7])
    d = int(s[8:10])
    if y < 1 or y > 9999:
        raise ValueError('year out of range')
    return datetime.date(y, m, d)


def format_date(d):
    return f"{d.year:04d}-{d.month:02d}-{d.day:02d}"


def parse_int(s):
    if not re.match(r'^[+-]?\d+$', s):
        raise ValueError('bad int')
    return int(s)


def add_days(d, n):
    try:
        res = d + datetime.timedelta(days=n)
    except OverflowError:
        raise ValueError('out of range')
    if res.year < 1 or res.year > 9999:
        raise ValueError('out of range')
    return res


def days_between(d1, d2):
    return (d1 - d2).days


def weekday_name(d):
    return ['Monday', 'Tuesday', 'Wednesday', 'Thursday',
            'Friday', 'Saturday', 'Sunday'][d.weekday()]


def process_query(line):
    tokens = line.split(' ')
    if len(tokens) == 2:
        if tokens[0] == 'weekday':
            try:
                d = parse_date(tokens[1])
                return weekday_name(d)
            except ValueError:
                return 'ERR'
        else:
            return 'ERR'
    elif len(tokens) == 3:
        if tokens[1] == '+':
            try:
                d = parse_date(tokens[0])
                n = parse_int(tokens[2])
                res = add_days(d, n)
                return format_date(res)
            except ValueError:
                return 'ERR'
        elif tokens[1] == '-':
            if is_date_token(tokens[2]):
                try:
                    d1 = parse_date(tokens[0])
                    d2 = parse_date(tokens[2])
                    return str(days_between(d1, d2))
                except ValueError:
                    return 'ERR'
            else:
                return 'ERR'
        else:
            return 'ERR'
    else:
        return 'ERR'


def selftest():
    # date parsing
    assert parse_date('2024-02-29') == datetime.date(2024, 2, 29)
    try:
        parse_date('2023-02-29')
        assert False, "should have raised"
    except ValueError:
        pass
    try:
        parse_date('2024-2-29')
        assert False
    except ValueError:
        pass
    try:
        parse_date('0000-01-01')
        assert False
    except ValueError:
        pass
    # add days
    assert process_query('2024-02-28 + 2') == '2024-03-01'
    assert process_query('2024-03-01 + -2') == '2024-02-28'
    assert process_query('2024-03-01 + -3') == '2024-02-27'
    assert process_query('2024-01-01 + +1') == '2024-01-02'
    # difference
    assert process_query('2024-03-01 - 2023-03-01') == '366'
    assert process_query('2023-03-01 - 2024-03-01') == '-366'
    assert process_query('0001-01-01 - 0001-01-01') == '0'
    # weekday
    assert process_query('weekday 2024-01-01') == 'Monday'
    assert process_query('weekday 2024-01-07') == 'Sunday'
    assert process_query('weekday 0001-01-01') == 'Monday'
    # out of range
    assert process_query('9999-12-31 + 1') == 'ERR'
    assert process_query('0001-01-01 + -1') == 'ERR'
    assert process_query('2024-01-01 + 1000000') == 'ERR'
    # malformed
    assert process_query('2024-01-01 + abc') == 'ERR'
    assert process_query('2024-01-01 - 2023-01-01 extra') == 'ERR'
    assert process_query('weekday') == 'ERR'
    assert process_query('2024-01-01') == 'ERR'
    assert process_query('2024-01-01 + 1 ') == 'ERR'
    assert process_query('2024-01-01  + 1') == 'ERR'
    assert process_query('2024-01-01 + 1.5') == 'ERR'
    assert process_query('2024-01-01 * 1') == 'ERR'
    assert process_query('') == 'ERR'
    assert process_query('2024-01-01 + 1 + 2') == 'ERR'
    # leap year edge
    assert process_query('2024-02-29 + 1') == '2024-03-01'
    assert process_query('2024-02-28 + 1') == '2024-02-29'
    assert process_query('2023-12-31 + 1') == '2024-01-01'
    assert process_query('2024-01-01 + -1') == '2023-12-31'
    # invalid date in queries
    assert process_query('2023-02-29 + 1') == 'ERR'
    assert process_query('2023-02-29 - 2023-01-01') == 'ERR'
    assert process_query('weekday 2023-02-29') == 'ERR'
    # month boundaries
    assert process_query('2024-01-31 + 1') == '2024-02-01'
    assert process_query('2024-12-31 + 1') == '2025-01-01'


if __name__ == "__main__":
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        print(process_query(line))
