import sys

def is_leap(year):
    """Check if a year is a leap year in the proleptic Gregorian calendar."""
    return (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)

def days_in_month(year, month):
    """Return the number of days in a given month of a given year."""
    if month == 2:
        return 29 if is_leap(year) else 28
    elif month in (4, 6, 9, 11):
        return 30
    else:
        return 31

def date_to_ordinal(year, month, day):
    """Convert a date to an ordinal number (days since 0001-01-01 = day 1)."""
    # Number of days from year 1 to end of previous year
    # For years 1..y-1, count days
    y = year - 1
    ord_days = y * 365 + y // 4 - y // 100 + y // 400
    # Add days for months before current month in current year
    for m in range(1, month):
        ord_days += days_in_month(year, m)
    # Add days in current month
    ord_days += day
    return ord_days

def ordinal_to_date(ord_val):
    """Convert an ordinal number back to (year, month, day)."""
    if ord_val < 1:
        return None
    
    # Binary search for year
    lo, hi = 1, 9999
    while lo <= hi:
        mid = (lo + hi) // 2
        mid_ord = date_to_ordinal(mid, 1, 1)
        if mid_ord <= ord_val:
            lo = mid + 1
        else:
            hi = mid - 1
    
    year = hi
    if year < 1 or year > 9999:
        return None
    
    # Now find month and day within that year
    remaining = ord_val - date_to_ordinal(year, 1, 1)
    # remaining is 0-based day offset within the year
    for month in range(1, 13):
        dim = days_in_month(year, month)
        if remaining < dim:
            day = remaining + 1
            return (year, month, day)
        remaining -= dim
    
    return None

def parse_date(date_str):
    """Parse a YYYY-MM-DD string. Return (year, month, day) or None if invalid."""
    parts = date_str.split('-')
    if len(parts) != 3:
        return None
    try:
        year = int(parts[0])
        month = int(parts[1])
        day = int(parts[2])
    except ValueError:
        return None
    
    if len(parts[0]) != 4 or len(parts[1]) != 2 or len(parts[2]) != 2:
        return None
    
    if not (1 <= year <= 9999):
        return None
    if not (1 <= month <= 12):
        return None
    if not (1 <= day <= days_in_month(year, month)):
        return None
    
    return (year, month, day)

def format_date(year, month, day):
    """Format a date as YYYY-MM-DD."""
    return f"{year:04d}-{month:02d}-{day:02d}"

def weekday_name(year, month, day):
    """Return the English weekday name for a valid date."""
    # Zeller's congruence or use known reference
    # 0001-01-01 was a Monday in proleptic Gregorian? Let's verify with known dates.
    # Actually, let's compute using the ordinal approach.
    # We know that 2024-01-01 is Monday per example.
    # Let's use a reference: 0001-01-01. What day was it?
    # Using standard library datetime would be easiest but we need to handle proleptic correctly.
    # Python's datetime uses proleptic Gregorian, so we can rely on its logic.
    # But let's compute manually.
    
    # Known: 2024-01-01 is Monday.
    ref_year, ref_month, ref_day = 2024, 1, 1
    ref_ord = date_to_ordinal(ref_year, ref_month, ref_day)
    cur_ord = date_to_ordinal(year, month, day)
    
    diff = cur_ord - ref_ord
    # 0 = Monday, 1 = Tuesday, ..., 6 = Sunday
    weekday_idx = diff % 7
    weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    return weekdays[weekday_idx]

def process_line(line):
    line = line.strip()
    if not line:
        return None
    
    tokens = line.split()
    
    try:
        if len(tokens) == 3 and tokens[1] == '+':
            # D + N
            date_str = tokens[0]
            n_str = tokens[2]
            parsed = parse_date(date_str)
            if parsed is None:
                return "ERR"
            year, month, day = parsed
            try:
                n = int(n_str)
            except ValueError:
                return "ERR"
            
            ord_val = date_to_ordinal(year, month, day)
            new_ord = ord_val + n
            
            result = ordinal_to_date(new_ord)
            if result is None:
                return "ERR"
            r_year, r_month, r_day = result
            if not (1 <= r_year <= 9999):
                return "ERR"
            return format_date(r_year, r_month, r_day)
        
        elif len(tokens) == 3 and tokens[1] == '-':
            # D1 - D2
            d1_str = tokens[0]
            d2_str = tokens[2]
            p1 = parse_date(d1_str)
            p2 = parse_date(d2_str)
            if p1 is None or p2 is None:
                return "ERR"
            ord1 = date_to_ordinal(p1[0], p1[1], p1[2])
            ord2 = date_to_ordinal(p2[0], p2[1], p2[2])
            return str(ord1 - ord2)
        
        elif len(tokens) == 2 and tokens[0] == 'weekday':
            # weekday D
            date_str = tokens[1]
            parsed = parse_date(date_str)
            if parsed is None:
                return "ERR"
            year, month, day = parsed
            return weekday_name(year, month, day)
        
        else:
            return "ERR"
    
    except Exception:
        return "ERR"

def main():
    output_lines = []
    for line in sys.stdin:
        line = line.rstrip('\n\r')
        if line.strip() == '':
            continue
        result = process_line(line)
        if result is not None:
            output_lines.append(result)
    
    for out in output_lines:
        print(out)

if __name__ == '__main__':
    main()
