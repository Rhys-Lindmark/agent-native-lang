import sys

def int_to_roman(num: int) -> str:
    """Convert an integer (1-3999) to a canonical Roman numeral string."""
    if num < 1 or num > 3999:
        return None
    
    val = [
        1000, 900, 500, 400,
        100, 90, 50, 40,
        10, 9, 5, 4,
        1
    ]
    syms = [
        "M", "CM", "D", "CD",
        "C", "XC", "L", "XL",
        "X", "IX", "V", "IV",
        "I"
    ]
    
    roman_num = ""
    i = 0
    while num > 0:
        for _ in range(num // val[i]):
            roman_num += syms[i]
            num -= val[i]
        i += 1
    return roman_num

def roman_to_int(s: str) -> int:
    """Convert a canonical Roman numeral string to an integer. Returns None if invalid."""
    # Check for empty string
    if not s:
        return None
    
    # Check all characters are valid Roman numeral characters (uppercase only)
    valid_chars = set("IVXLCDM")
    for c in s:
        if c not in valid_chars:
            return None
    
    # Parse the Roman numeral and convert back to integer
    roman_map = {
        'I': 1,
        'V': 5,
        'X': 10,
        'L': 50,
        'C': 100,
        'D': 500,
        'M': 1000
    }
    
    total = 0
    prev_value = 0
    
    for char in reversed(s):
        curr_value = roman_map[char]
        if curr_value < prev_value:
            total -= curr_value
        else:
            total += curr_value
        prev_value = curr_value
    
    # Verify it's canonical by converting back to Roman
    if total < 1 or total > 3999:
        return None
    
    canonical = int_to_roman(total)
    if canonical != s:
        return None
    
    return total

def is_valid_decimal(s: str) -> bool:
    """Check if s is a valid decimal integer with no sign and no leading zero."""
    if not s:
        return False
    # Must be all digits
    if not s.isdigit():
        return False
    # No leading zero unless the number itself is "0"
    if len(s) > 1 and s[0] == '0':
        return False
    return True

def process_line(line: str) -> str:
    line = line.strip()
    if not line:
        return None  # Skip blank lines
    
    parts = line.split(' ')
    if len(parts) == 0:
        return "ERR"
    
    command = parts[0]
    
    if command == "toroman":
        if len(parts) != 2:
            return "ERR"
        arg = parts[1]
        if not is_valid_decimal(arg):
            return "ERR"
        try:
            num = int(arg)
        except ValueError:
            return "ERR"
        result = int_to_roman(num)
        if result is None:
            return "ERR"
        return result
    
    elif command == "fromroman":
        if len(parts) != 2:
            return "ERR"
        arg = parts[1]
        result = roman_to_int(arg)
        if result is None:
            return "ERR"
        return str(result)
    
    elif command == "add":
        if len(parts) != 3:
            return "ERR"
        arg1 = parts[1]
        arg2 = parts[2]
        val1 = roman_to_int(arg1)
        val2 = roman_to_int(arg2)
        if val1 is None or val2 is None:
            return "ERR"
        total = val1 + val2
        result = int_to_roman(total)
        if result is None:
            return "ERR"
        return result
    
    else:
        return "ERR"

def main():
    output_lines = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        result = process_line(line)
        if result is not None:
            output_lines.append(result)
    
    for line in output_lines:
        print(line)

if __name__ == "__main__":
    main()
