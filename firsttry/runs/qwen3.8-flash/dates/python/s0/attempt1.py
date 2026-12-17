import sys

def is_leap(year):
    """Return True if the given year is a leap year in the proleptic Gregorian calendar."""
    return (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)

def days_in_month(year, month):
    """Return the number of days in the given month of the given year."""
    if month == 2:
        return 29 if is_leap(year) else 28
    elif month in (4, 6, 9, 11):
        return 30
    else:
        return 31

def date_to_days(year, month, day):
    """
    Convert a date to the number of days since 0001-01-01.
    Returns None if the date is invalid or out of range [0001-01-01, 9999-12-31].
    """
    # Validate year range
    if year < 1 or year > 9999:
        return None
    
    # Validate month range
    if month < 1 or month > 12:
        return None
    
    # Validate day range
    if day < 1 or day > days_in_month(year, month):
        return None
    
    # Calculate days from year 1 to year-1
    # For each full year y, it contributes 365 + (1 if leap else 0) days
    # Number of leap years from year 1 to year n-1:
    # floor((n-1)/4) - floor((n-1)/100) + floor((n-1)/400)
    # But we need to be careful: year 1 is not a leap year in our calculation? 
    # Actually, let's think differently.
    
    # Days before current year
    # Years 1 through year-1
    y = year - 1
    if y <= 0:
        days_before_year = 0
    else:
        # Number of complete years from 1 to y
        # Each year has 365 days plus leap days
        # Leap years are those divisible by 4, except centuries not divisible by 400
        # Count of leap years from 1 to y:
        # floor(y/4) - floor(y/100) + floor(y/400)
        # But wait: year 0 doesn't exist in our calendar. We start at year 1.
        # A year Y is leap if (Y%4==0 and Y%100!=0) or Y%400==0
        # From year 1 to year y inclusive? No, we want years 1 to year-1, which is 1 to y.
        # So count leap years in [1, y]:
        leaps = y // 4 - y // 100 + y // 400
        days_before_year = y * 365 + leaps
    
    # Days before current month in current year
    days_before_month = 0
    for m in range(1, month):
        days_before_month += days_in_month(year, m)
    
    # Days in current month (day - 1 because day 1 contributes 0 extra days after month start)
    total_days = days_before_year + days_before_month + (day - 1)
    
    return total_days

def days_to_date(days_since_epoch):
    """
    Convert a number of days since 0001-01-01 back to a date (year, month, day).
    Returns None if the result is outside the valid range [0001-01-01, 9999-12-31].
    """
    if days_since_epoch < 0:
        return None
    
    # Find the year
    # Binary search or iterative approach
    # Let's use an approximation first then adjust
    
    # Approximate year: each year ~365.2425 days
    approx_year = int(days_since_epoch / 365.2425) + 1
    if approx_year < 1:
        approx_year = 1
    if approx_year > 10000:
        approx_year = 10000
    
    # Adjust to find exact year
    while True:
        if approx_year > 9999:
            return None
        days_at_start_of_year = date_to_days(approx_year, 1, 1)
        if days_at_start_of_year is None:
            return None
        if days_at_start_of_year > days_since_epoch:
            approx_year -= 1
        elif date_to_days(approx_year + 1, 1, 1) is not None and date_to_days(approx_year + 1, 1, 1) <= days_since_epoch:
            approx_year += 1
        else:
            break
    
    year = approx_year
    remaining = days_since_epoch - date_to_days(year, 1, 1)
    
    # Find the month
    month = 1
    while month <= 12:
        dim = days_in_month(year, month)
        if remaining < dim:
            break
        remaining -= dim
        month += 1
    
    if month > 12:
        return None
    
    day = remaining + 1
    
    # Validate final date
    if year < 1 or year > 9999:
        return None
    if month < 1 or month > 12:
        return None
    if day < 1 or day > days_in_month(year, month):
        return None
    
    return (year, month, day)

def parse_date(date_str):
    """
    Parse a date string in YYYY-MM-DD format.
    Returns (year, month, day) tuple or None if invalid.
    """
    parts = date_str.split('-')
    if len(parts) != 3:
        return None
    
    try:
        year = int(parts[0])
        month = int(parts[1])
        day = int(parts[2])
    except ValueError:
        return None
    
    # Check that the string representation matches exactly (no leading zeros issues beyond what's expected)
    # The input is guaranteed to be YYYY-MM-DD with 4-digit year, 2-digit month and day
    if len(parts[0]) != 4 or len(parts[1]) != 2 or len(parts[2]) != 2:
        return None
    
    # Validate ranges
    if year < 1 or year > 9999:
        return None
    if month < 1 or month > 12:
        return None
    if day < 1 or day > days_in_month(year, month):
        return None
    
    return (year, month, day)

def weekday_name(days_since_epoch):
    """
    Return the English weekday name for the given number of days since 0001-01-01.
    0001-01-01 was a Monday.
    """
    weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    return weekdays[days_since_epoch % 7]

def process_line(line):
    """
    Process a single query line and return the result string.
    """
    line = line.strip()
    if not line:
        return None  # Skip blank lines
    
    tokens = line.split()
    if len(tokens) == 0:
        return "ERR"
    
    # Determine the type of query
    if tokens[0] == "weekday":
        if len(tokens) != 2:
            return "ERR"
        date_str = tokens[1]
        parsed = parse_date(date_str)
        if parsed is None:
            return "ERR"
        year, month, day = parsed
        d = date_to_days(year, month, day)
        if d is None:
            return "ERR"
        return weekday_name(d)
    
    elif len(tokens) == 3:
        # Could be D + N or D1 - D2
        op = tokens[1]
        if op == "+":
            # D + N
            date_str = tokens[0]
            n_str = tokens[2]
            parsed = parse_date(date_str)
            if parsed is None:
                return "ERR"
            try:
                n = int(n_str)
            except ValueError:
                return "ERR"
            
            year, month, day = parsed
            d = date_to_days(year, month, day)
            if d is None:
                return "ERR"
            
            new_d = d + n
            result = days_to_date(new_d)
            if result is None:
                return "ERR"
            
            ry, rm, rd = result
            return f"{ry:04d}-{rm:02d}-{rd:02d}"
        
        elif op == "-":
            # D1 - D2
            date_str1 = tokens[0]
            date_str2 = tokens[2]
            parsed1 = parse_date(date_str1)
            parsed2 = parse_date(date_str2)
            if parsed1 is None or parsed2 is None:
                return "ERR"
            
            y1, m1, d1 = parsed1
            y2, m2, d2 = parsed2
            
            days1 = date_to_days(y1, m1, d1)
            days2 = date_to_days(y2, m2, d2)
            
            if days1 is None or days2 is None:
                return "ERR"
            
            diff = days1 - days2
            return str(diff)
        
        else:
            return "ERR"
    
    else:
        return "ERR"

def main():
    for line in sys.stdin:
        result = process_line(line)
        if result is not None:
            print(result)

if __name__ == "__main__":
    main()
