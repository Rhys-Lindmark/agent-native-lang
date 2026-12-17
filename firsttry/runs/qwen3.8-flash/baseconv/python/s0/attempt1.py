import sys

def parse_base(s):
    """Parse a base string. Must be decimal integer 2-36, no sign, no leading zeros."""
    if not s:
        return None
    # Check all characters are digits
    if not s.isdigit():
        return None
    # No leading zeros (unless the number itself is "0", but bases start at 2)
    if len(s) > 1 and s[0] == '0':
        return None
    try:
        val = int(s)
    except ValueError:
        return None
    if val < 2 or val > 36:
        return None
    return val

def digit_value(c, base):
    """Return the numeric value of character c in given base, or None if invalid."""
    if '0' <= c <= '9':
        v = ord(c) - ord('0')
    elif 'a' <= c <= 'z':
        v = ord(c) - ord('a') + 10
    elif 'A' <= c <= 'Z':
        v = ord(c) - ord('A') + 10
    else:
        return None
    if v >= base:
        return None
    return v

def convert_to_int(d_str, base):
    """Convert digit string d_str from given base to an integer.
    Returns (value, error_type) where error_type is None on success, 'ERR' on invalid digit.
    Also checks for overflow beyond 2^64 - 1.
    """
    if not d_str:
        return (None, 'ERR')
    
    value = 0
    max_val = (1 << 64)  # 2^64
    
    for c in d_str:
        dv = digit_value(c, base)
        if dv is None:
            return (None, 'ERR')
        value = value * base + dv
        if value >= max_val:
            # We need to check if it's exactly 2^64 or more
            # But we also need to make sure all remaining digits are valid before reporting OVERFLOW
            # Actually, per spec: "Check F and T before D. If any digit of D is invalid, print ERR even if the value would be 2^64 or more."
            # So we should continue checking validity of all digits first, then check overflow.
            pass
    
    # All digits are valid now. Check overflow.
    if value >= max_val:
        return (None, 'OVERFLOW')
    
    return (value, None)

def convert_from_int(value, base):
    """Convert an integer value to a string in the given base using lowercase letters."""
    if value == 0:
        return "0"
    
    digits = []
    while value > 0:
        remainder = value % base
        if remainder < 10:
            digits.append(chr(ord('0') + remainder))
        else:
            digits.append(chr(ord('a') + remainder - 10))
        value //= base
    
    digits.reverse()
    return ''.join(digits)

def process_line(line):
    line = line.rstrip('\n').rstrip('\r')
    if not line:
        return "ERR"
    
    tokens = line.split(' ')
    if len(tokens) != 3:
        return "ERR"
    
    f_str, t_str, d_str = tokens
    
    # Parse bases
    f = parse_base(f_str)
    if f is None:
        return "ERR"
    
    t = parse_base(t_str)
    if t is None:
        return "ERR"
    
    # Convert D from base F to integer, checking validity and overflow
    value, err = convert_to_int(d_str, f)
    if err == 'ERR':
        return "ERR"
    if err == 'OVERFLOW':
        return "OVERFLOW"
    
    # Convert value to base T
    result = convert_from_int(value, t)
    return result

def main():
    output_lines = []
    for line in sys.stdin:
        result = process_line(line)
        output_lines.append(result)
    
    sys.stdout.write('\n'.join(output_lines))
    if output_lines:
        sys.stdout.write('\n')

if __name__ == '__main__':
    main()
