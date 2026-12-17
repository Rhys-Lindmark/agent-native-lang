import sys
from datetime import date, timedelta

def solve():
    # The proleptic Gregorian calendar is exactly what Python's datetime module 
    # implements for dates from year 1 onwards.
    # Range: 0001-01-01 to 9999-12-31.
    
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        
        try:
            parts = line.split()
            
            # Case 1: weekday D
            if len(parts) == 2 and parts[0] == 'weekday':
                date_str = parts[1]
                d = parse_date(date_str)
                # isoweekday(): Monday is 1, Sunday is 7
                weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
                print(weekdays[d.isoweekday() - 1])
                
            # Case 2: D + N
            elif len(parts) == 3 and parts[1] == '+':
                date_str = parts[0]
                n_str = parts[2]
                d = parse_date(date_str)
                n = int(n_str)
                res = d + timedelta(days=n)
                if not (1 <= res.year <= 9999):
                    print("ERR")
                else:
                    print(res.strftime("%Y-%m-%d"))
            
            # Case 3: D1 - D2
            elif len(parts) == 3 and parts[1] == '-':
                date_str1 = parts[0]
                date_str2 = parts[2]
                d1 = parse_date(date_str1)
                d2 = parse_date(date_str2)
                diff = (d1 - d2).days
                print(diff)
            
            else:
                print("ERR")
                
        except (ValueError, IndexError):
            print("ERR")

def parse_date(date_str):
    """
    Parses YYYY-MM-DD and ensures it is a valid date.
    Strictly checks format to avoid datetime.date accepting 
    single digit years or months if not padded.
    """
    if len(date_str) != 10 or date_str[4] != '-' or date_str[7] != '-':
        raise ValueError("Invalid format")
    
    # Split and convert to int to trigger ValueError if not digits
    y, m, d = map(int, date_str.split('-'))
    
    # date() constructor validates the calendar rules (leap years, etc.)
    # Range 1 to 9999 is standard for Python's date object.
    return date(y, m, d)

if __name__ == "__main__":
    solve()

