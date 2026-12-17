import sys
from datetime import datetime, timedelta

def is_leap(year):
    if year % 4 != 0:
        return False
    elif year % 100 != 0:
        return True
    else:
        return year % 400 == 0

def validate_date(date_str):
    try:
        year, month, day = map(int, date_str.split('-'))
        if not (1 <= year <= 9999 and 1 <= month <= 12 and 1 <= day <= 31):
            return False
        if month in [4, 6, 9, 11] and day > 30:
            return False
        if month == 2:
            if is_leap(year):
                if day > 29:
                    return False
            else:
                if day > 28:
                    return False
        return True
    except:
        return False

def parse_date(date_str):
    if not validate_date(date_str):
        return None
    year, month, day = map(int, date_str.split('-'))
    return (year, month, day)

def date_to_ordinal(year, month, day):
    ordinal = 0
    for y in range(1, year):
        ordinal += 366 if is_leap(y) else 365
    for m in range(1, month):
        if m in [4, 6, 9, 11]:
            ordinal += 30
        elif m == 2:
            ordinal += 29 if is_leap(year) else 28
        else:
            ordinal += 31
    ordinal += day - 1
    return ordinal

def ordinal_to_date(ordinal):
    if ordinal < 0:
        return None
    year = 1
    while True:
        days_in_year = 366 if is_leap(year) else 365
        if ordinal < days_in_year:
            break
        ordinal -= days_in_year
        year += 1
    month = 1
    while True:
        if month in [4, 6, 9, 11]:
            days_in_month = 30
        elif month == 2:
            days_in_month = 29 if is_leap(year) else 28
        else:
            days_in_month = 31
        if ordinal < days_in_month:
            break
        ordinal -= days_in_month
        month += 1
    day = ordinal + 1
    return (year, month, day)

def format_date(year, month, day):
    return f"{year:04d}-{month:02d}-{day:02d}"

def weekday_name(year, month, day):
    ordinal = date_to_ordinal(year, month, day)
    return ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"][ordinal % 7]

def process_query(line):
    tokens = line.strip().split()
    if not tokens:
        return "ERR"
    if tokens[0] == "weekday":
        if len(tokens) != 2:
            return "ERR"
        date_str = tokens[1]
        date = parse_date(date_str)
        if date is None:
            return "ERR"
        year, month, day = date
        return weekday_name(year, month, day)
    elif len(tokens) == 3:
        date_str, op, arg = tokens
        if op == "+":
            date = parse_date(date_str)
            if date is None:
                return "ERR"
            try:
                n = int(arg)
            except:
                return "ERR"
            year, month, day = date
            ordinal = date_to_ordinal(year, month, day) + n
            if ordinal < 0 or ordinal > 3652058:  # 9999-12-31 is 3652058 days after 0001-01-01
                return "ERR"
            new_date = ordinal_to_date(ordinal)
            return format_date(*new_date)
        elif op == "-":
            date1 = parse_date(date_str)
            date2 = parse_date(arg)
            if date1 is None or date2 is None:
                return "ERR"
            ord1 = date_to_ordinal(*date1)
            ord2 = date_to_ordinal(*date2)
            days = ord1 - ord2
            return str(days)
        else:
            return "ERR"
    else:
        return "ERR"

def main():
    for line in sys.stdin:
        line = line.strip()
        if line:
            result = process_query(line)
            print(result)
    sys.exit(0)

if __name__ == "__main__":
    main()
