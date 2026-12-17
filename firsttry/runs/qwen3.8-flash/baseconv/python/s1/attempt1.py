import sys

def solve():
    for line in sys.stdin:
        line = line.rstrip('\n\r')
        if not line:
            # Empty lines? The problem says "Each non-empty input line", so we can skip empty lines.
            continue
        
        tokens = line.split(' ')
        
        # Check if exactly three tokens
        if len(tokens) != 3:
            print("ERR")
            continue
        
        F_str, T_str, D_str = tokens
        
        # Validate F and T first
        def validate_base(b_str):
            # Must be decimal integer from 2 to 36, without sign or leading zeros
            if not b_str:
                return False
            # Check all chars are digits
            if not b_str.isdigit():
                return False
            # No leading zeros (unless the number is just "0", but 0 is not valid base anyway)
            if len(b_str) > 1 and b_str[0] == '0':
                return False
            try:
                val = int(b_str)
            except ValueError:
                return False
            if val < 2 or val > 36:
                return False
            return True
        
        if not validate_base(F_str) or not validate_base(T_str):
            print("ERR")
            continue
        
        F = int(F_str)
        T = int(T_str)
        
        # Validate D: one or more digits valid in base F
        if not D_str:
            print("ERR")
            continue
        
        # Map character to value
        def char_to_val(c):
            if '0' <= c <= '9':
                return ord(c) - ord('0')
            elif 'a' <= c <= 'z':
                return 10 + ord(c) - ord('a')
            elif 'A' <= c <= 'Z':
                return 10 + ord(c) - ord('A')
            else:
                return None
        
        # Check each digit of D
        values = []
        for c in D_str:
            v = char_to_val(c)
            if v is None or v >= F:
                print("ERR")
                break
            values.append(v)
        else:
            # All digits valid, compute the value
            num = 0
            overflow = False
            for v in values:
                num = num * F + v
                if num >= 2**64:
                    overflow = True
                    # We can break early but need to ensure we don't miss anything, though once overflow, it's OVERFLOW
                    # But wait, the problem says "If any digit of D is invalid, print ERR even if the value would be 2^64 or more."
                    # This means we must validate ALL digits first before checking overflow.
                    # So we should NOT break on overflow during validation phase.
                    # Let's restructure: validate all digits first, then compute value with overflow check.
                    pass
            
            # Actually, let me redo this properly.
            # First validate all digits (already done above via the loop that breaks on invalid).
            # If we reached here, all digits are valid. Now compute value and check overflow.
            
            num = 0
            for v in values:
                num = num * F + v
                if num >= 2**64:
                    print("OVERFLOW")
                    break
            else:
                # Convert num to base T
                if num == 0:
                    print("0")
                else:
                    digits = []
                    while num > 0:
                        remainder = num % T
                        num //= T
                        if remainder < 10:
                            digits.append(str(remainder))
                        else:
                            digits.append(chr(ord('a') + remainder - 10))
                    print(''.join(reversed(digits)))
            continue
        
        # If we broke out of the for-else due to invalid digit, ERR was already printed.
        # But wait, the structure above has a bug: the `for...else` with break.
        # Let me rewrite more cleanly.

def main():
    for line in sys.stdin:
        line = line.rstrip('\n\r')
        if not line:
            continue
        
        tokens = line.split(' ')
        
        if len(tokens) != 3:
            print("ERR")
            continue
        
        F_str, T_str, D_str = tokens
        
        # Validate F and T
        def validate_base(b_str):
            if not b_str:
                return False
            if not b_str.isdigit():
                return False
            if len(b_str) > 1 and b_str[0] == '0':
                return False
            val = int(b_str)
            return 2 <= val <= 36
        
        if not validate_base(F_str) or not validate_base(T_str):
            print("ERR")
            continue
        
        F = int(F_str)
        T = int(T_str)
        
        if not D_str:
            print("ERR")
            continue
        
        def char_to_val(c):
            if '0' <= c <= '9':
                return ord(c) - ord('0')
            elif 'a' <= c <= 'z':
                return 10 + ord(c) - ord('a')
            elif 'A' <= c <= 'Z':
                return 10 + ord(c) - ord('A')
            else:
                return None
        
        values = []
        valid_digits = True
        for c in D_str:
            v = char_to_val(c)
            if v is None or v >= F:
                valid_digits = False
                break
            values.append(v)
        
        if not valid_digits:
            print("ERR")
            continue
        
        # Compute value and check overflow
        num = 0
        overflow = False
        for v in values:
            num = num * F + v
            if num >= 2**64:
                overflow = True
                break
        
        if overflow:
            print("OVERFLOW")
            continue
        
        # Convert to base T
        if num == 0:
            print("0")
        else:
            digits = []
            n = num
            while n > 0:
                r = n % T
                n //= T
                if r < 10:
                    digits.append(str(r))
                else:
                    digits.append(chr(ord('a') + r - 10))
            print(''.join(reversed(digits)))

if __name__ == "__main__":
    main()
