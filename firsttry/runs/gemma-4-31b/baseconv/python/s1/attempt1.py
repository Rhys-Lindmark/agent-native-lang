import sys

def solve():
    # Precompute digit map for bases up to 36
    chars = "0123456789abcdefghijklmnopqrstuvwxyz"
    val_map = {c: i for i, c in enumerate(chars)}
    
    # Limit for OVERFLOW (2^64)
    LIMIT = 1 << 64

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        
        tokens = line.split()
        if len(tokens) != 3:
            print("ERR")
            continue
        
        f_str, t_str, d_str = tokens
        
        # Validate F and T
        # Must be decimal integers 2-36, no sign, no leading zeros
        def is_valid_base_str(s):
            if not s.isdigit():
                return False
            if len(s) > 1 and s[0] == '0':
                return False
            try:
                val = int(s)
                return 2 <= val <= 36
            except ValueError:
                return False

        if not is_valid_base_str(f_str) or not is_valid_base_str(t_str):
            print("ERR")
            continue
            
        f = int(f_str)
        t = int(t_str)
        
        # Validate D and convert to decimal
        decimal_value = 0
        is_err = False
        for char in d_str:
            c_lower = char.lower()
            if c_lower not in val_map:
                is_err = True
                break
            val = val_map[c_lower]
            if val >= f:
                is_err = True
                break
            decimal_value = decimal_value * f + val
            
        if is_err:
            print("ERR")
            continue
            
        # Check for overflow
        if decimal_value >= LIMIT:
            print("OVERFLOW")
            continue
            
        # Convert decimal to base T
        if decimal_value == 0:
            print("0")
            continue
            
        res = []
        temp_val = decimal_value
        while temp_val > 0:
            res.append(chars[temp_val % t])
            temp_val //= t
            
        print("".join(reversed(res)))

if __name__ == "__main__":
    solve()

