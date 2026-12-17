import sys

def to_roman(n):
    if not (1 <= n <= 3999):
        return "ERR"
    
    # Standard subtractive notation mapping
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

def from_roman(s):
    # Basic validation: uppercase letters only
    if not s or not s.isalpha() or not s.isupper():
        return None
    
    # Map of single characters to values
    vals = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
    
    # Check if all characters are valid Roman numerals
    if any(char not in vals for char in s):
        return None

    total = 0
    i = 0
    while i < len(s):
        curr = vals[s[i]]
        next_val = vals[s[i+1]] if i + 1 < len(s) else 0
        
        if next_val > curr:
            # Subtractive pair
            # Only specific pairs are allowed in canonical form:
            # IV, IX, XL, XC, CD, CM
            pair = s[i:i+2]
            if pair not in {"IV", "IX", "XL", "XC", "CD", "CM"}:
                return None
            total += (next_val - curr)
            i += 2
        else:
            total += curr
            i += 1
            
    # Validation: The generated Roman numeral must be canonical.
    # The easiest way to check if it's canonical is to convert it back.
    if to_roman(total) == s:
        return total
    return None

def main():
    # Read from stdin
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        
        parts = line.split(' ')
        cmd = parts[0]
        
        if cmd == "toroman":
            if len(parts) != 2:
                print("ERR")
                continue
            arg = parts[1]
            # Check if arg is a valid positive integer string (no sign, no leading zero)
            if arg.isdigit() and (len(arg) == 1 or arg[0] != '0'):
                try:
                    n = int(arg)
                    res = to_roman(n)
                    print(res)
                except ValueError:
                    print("ERR")
            else:
                print("ERR")
                
        elif cmd == "fromroman":
            if len(parts) != 2:
                print("ERR")
                continue
            arg = parts[1]
            val = from_roman(arg)
            if val is not None:
                print(val)
            else:
                print("ERR")
                
        elif cmd == "add":
            if len(parts) != 3:
                print("ERR")
                continue
            s1, s2 = parts[1], parts[2]
            v1 = from_roman(s1)
            v2 = from_roman(s2)
            if v1 is not None and v2 is not None:
                res_val = v1 + v2
                res_roman = to_roman(res_val)
                print(res_roman)
            else:
                print("ERR")
        else:
            print("ERR")

if __name__ == "__main__":
    main()

