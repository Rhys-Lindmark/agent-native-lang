import sys
from datetime import date, timedelta

def is_valid_date_str(s):
    """Checks if the string is exactly YYYY-MM-DD and represents a valid date."""
    if len(s) != 10:
        return False
    if s[4] != '-' or s[7] != '-':
        return False
    
    parts = s.split('-')
    if len(parts) != 3:
        return False
    
    try:
        # Ensure all parts are numeric and have correct lengths
        if not (parts[0].isdigit() and len(parts[0]) == 4 and 
                parts[1].isdigit() and len(parts[1]) == 2 and 
                parts[2].isdigit() and len(parts[2]) == 2):
            return False
        
        y, m, d = map(int, parts)
        # datetime.date handles Gregorian rules and range 1-9999
        # It will raise ValueError if the date is invalid (e.g. 2023-02-29)
        date(y, m, d)
        return True
    except ValueError:
        return False

def solve():
    # Standard weekday names
    weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        
        parts = line.split()
        
        try:
            if len(parts) == 3:
                # Case: D + N or D1 - D2
                d1_str = parts[0]
                op = parts[1]
                d2_str = parts[2]
                
                if not is_valid_date_str(d1_str):
                    print("ERR")
                    continue
                
                d1 = date(*map(int, d1_str.split('-')))
                
                if op == '+':
                    # D + N
                    try:
                        n = int(d2_str)
                        res_date = d1 + timedelta(days=n)
                        # Range check: 0001-01-01 to 9999-12-31
                        if res_date.year < 1 or res_date.year > 9999:
                            print("ERR")
                        else:
                            print(res_date.strftime("%Y-%m-%d"))
                    except ValueError:
                        print("ERR")
                elif op == '-':
                    # D1 - D2
                    if not is_valid_date_str(d2_str):
                        print("ERR")
                        continue
                    d2 = date(*map(int, d2_str.split('-')))
                    diff = (d1 - d2).days
                    print(diff)
                else:
                    print("ERR")
                    
            elif len(parts) == 2:
                # Case: weekday D
                if parts[0] == 'weekday':
                    d_str = parts[1]
                    if not is_valid_date_str(d_str):
                        print("ERR")
                        continue
                    d = date(*map(int, d_str.split('-')))
                    # weekday() returns 0 for Monday, 6 for Sunday
                    print(weekdays[d.weekday()])
                else:
                    print("ERR")
            else:
                print("ERR")
                
        except Exception:
            print("ERR")

if __name__ == "__main__":
    solve()
