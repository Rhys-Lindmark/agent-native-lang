import sys
from datetime import datetime, timedelta

def is_leap(year):
    if year % 4 != 0:
        return False
    if year % 100 != 0:
        return True
    return year % 400 == 0

def validate_date(date_str):
    try:
        year, month, day = map(int, date_str.split('-'))
    except:
        return False
    if year < 1 or year > 9999:
        return False
    if month < 1 or month > 12:
        return False
    if day < 1:
        return False
    if month in [1, 3, 5, 7, 8, 10, 12]:
        max_day = 31
    elif month in [4, 6, 9, 11]:
        max_day = 30
    else:  # February
        max_day = 29 if is_leap(year) else 28
    if day > max_day:
        return False
    return (year, month, day)

def parse_date(date_str):
    parts = validate_date(date_str)
    if not parts:
        return None
    return datetime(parts[0], parts[1], parts[2])

def format_date(dt):
    return dt.strftime("%Y-%m-%d")

def weekday_name(dt):
    return dt.strftime("%A")

def parse_query(line):
    line = line.strip()
    if not line:
        return None
    tokens = line.split()
    if len(tokens) == 3:
        if tokens[1] == '+':
            date = parse_date(tokens[0])
            if date is None:
                return None
            try:
                n = int(tokens[2])
            except:
                return None
            return ('add', date, n)
        elif tokens[1] == '-':
            date1 = parse_date(tokens[0])
            date2 = parse_date(tokens[2])
            if date1 is None or date2 is None:
                return None
            return ('sub', date1, date2)
    elif len(tokens) == 2 and tokens[0] == 'weekday':
        date = parse_date(tokens[1])
        if date is None:
            return None
        return ('weekday', date)
    return None

def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        query = parse_query(line)
        if query is None:
            print("ERR")
            continue
        op = query[0]
        if op == 'add':
            date, n = query[1], query[2]
            try:
                new_date = date + timedelta(days=n)
            except:
                print("ERR")
                continue
            if new_date.year < 1 or new_date.year > 9999:
                print("ERR")
            else:
                print(format_date(new_date))
        elif op == 'sub':
            date1, date2 = query[1], query[2]
            delta = date1 - date2
            days = delta.days
            print(days)
        elif op == 'weekday':
            date = query[1]
            print(weekday_name(date))

if __name__ == '__main__':
    main()
