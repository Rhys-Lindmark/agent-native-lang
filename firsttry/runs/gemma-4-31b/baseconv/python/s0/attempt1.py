import sys

def solve():
    # Map for base conversion digits
    digits = "0123456789abcdefghijklmnopqrstuvwxyz"
    
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
            
        parts = line.split(' ')
        if len(parts) != 3:
            print("ERR")
            continue
            
        f_str, t_str, d_str = parts
        
        # Validate F and T: decimal integers 2-36, no leading zeros, no sign
        def is_valid_base_str(s):
            if not s: return False
            if s[0] == '0': return False
            if not s.isdigit(): return False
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
        
        # Validate D: valid digits for base F
        val_decimal = 0
        is_err = False
        if not d_str:
            is_err = True
        else:
            for char in d_str:
                # Find value of character
                if '0' <= char <= '9':
                    digit_val = ord(char) - ord('0')
                elif 'a' <= char <= 'z':
                    digit_val = ord(char) - ord('a') + 10
                elif 'A' <= char <= 'Z':
                    digit_val = ord(char) - ord('A') + 10
                else:
                    is_err = True
                    break
                
                if digit_val >= f:
                    is_err = True
                    break
                
                val_decimal = val_decimal * f + digit_val
        
        if is_err:
            print("ERR")
            continue
            
        # Check Overflow: 2^64 or more
        if val_decimal >= 18446744073709551616: # 2^64
            print("OVERFLOW")
            continue
            
        # Convert decimal value to base T
        if val_decimal == 0:
            print("0")
        else:
            res = []
            temp_val = val_decimal
            while temp_val > 0:
                res.append(digits[temp_val % t])
                temp_val //= t
            print("".join(reversed(res)))

if __name__ == "__main__":
    solve()
