import sys

def int_to_roman(n):
    if not (1 <= n <= 3999):
        return None
    
    # Standard subtractive forms mapping
    mapping = [
        (1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'),
        (100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'),
        (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')
    ]
    
    result = []
    for value, symbol in mapping:
        while n >= value:
            result.append(symbol)
            n -= value
    return "".join(result)

def roman_to_int(s):
    # Valid Roman numerals must follow the canonical form.
    # A simple way to validate canonical form is to convert it to int,
    # then convert that int back to Roman and check if it matches the input.
    mapping = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
    
    # Check for invalid characters
    if not s or any(c not in mapping for c in s):
        return None
    
    total = 0
    prev_val = 0
    # Calculate value from right to left to handle subtractive forms easily
    for char in reversed(s):
        val = mapping[char]
        if val < prev_val:
            total -= val
        else:
            total += val
        prev_val = val
    
    # Validate canonical form by round-tripping
    if 1 <= total <= 3999 and int_to_roman(total) == s:
        return total
    return None

def solve():
    # Read from stdin line by line
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        
        parts = line.split(' ')
        cmd = parts[0]
        
        try:
            if cmd == 'toroman':
                if len(parts) != 2:
                    print("ERR")
                    continue
                
                arg = parts[1]
                # Validate N: no sign, no leading zero unless N=0 (though 1..3999)
                if not arg.isdigit() or (len(arg) > 1 and arg[0] == '0'):
                    print("ERR")
                    continue
                
                n = int(arg)
                res = int_to_roman(n)
                print(res if res else "ERR")
                
            elif cmd == 'fromroman':
                if len(parts) != 2:
                    print("ERR")
                    continue
                
                res = roman_to_int(parts[1])
                print(res if res is not None else "ERR")
                
            elif cmd == 'add':
                if len(parts) != 3:
                    print("ERR")
                    continue
                
                v1 = roman_to_int(parts[1])
                v2 = roman_to_int(parts[2])
                
                if v1 is None or v2 is None:
                    print("ERR")
                    continue
                
                total = v1 + v2
                res = int_to_roman(total)
                print(res if res else "ERR")
                
            else:
                print("ERR")
        except Exception:
            print("ERR")

if __name__ == "__main__":
    solve()

