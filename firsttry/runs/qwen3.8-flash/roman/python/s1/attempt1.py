import sys

def int_to_roman(num: int) -> str:
    """Convert an integer (1-3999) to a Roman numeral string."""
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
    
    # All characters must be uppercase Roman numerals
    valid_chars = set("IVXLCDM")
    for c in s:
        if c not in valid_chars:
            return None
    
    # Map each character to its value
    char_val = {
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
    
    # Process from right to left
    for c in reversed(s):
        curr_value = char_val[c]
        if curr_value < prev_value:
            total -= curr_value
        else:
            total += curr_value
        prev_value = curr_value
    
    # Verify it's canonical by converting back
    if total < 1 or total > 3999:
        return None
    
    canonical = int_to_roman(total)
    if canonical != s:
        return None
    
    return total


def main():
    output_lines = []
    
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        
        tokens = line.split()
        
        if len(tokens) == 0:
            output_lines.append("ERR")
            continue
        
        cmd = tokens[0]
        
        try:
            if cmd == "toroman":
                if len(tokens) != 2:
                    output_lines.append("ERR")
                    continue
                
                n_str = tokens[1]
                
                # Must be a positive integer with no sign and no leading zero
                # Check it's all digits
                if not n_str.isdigit():
                    output_lines.append("ERR")
                    continue
                
                # No leading zeros unless it's just "0", but 0 is out of range anyway
                if len(n_str) > 1 and n_str[0] == '0':
                    output_lines.append("ERR")
                    continue
                
                n = int(n_str)
                
                if n < 1 or n > 3999:
                    output_lines.append("ERR")
                    continue
                
                result = int_to_roman(n)
                if result is None:
                    output_lines.append("ERR")
                else:
                    output_lines.append(result)
                    
            elif cmd == "fromroman":
                if len(tokens) != 2:
                    output_lines.append("ERR")
                    continue
                
                s = tokens[1]
                result = roman_to_int(s)
                if result is None:
                    output_lines.append("ERR")
                else:
                    output_lines.append(str(result))
                    
            elif cmd == "add":
                if len(tokens) != 3:
                    output_lines.append("ERR")
                    continue
                
                s1 = tokens[1]
                s2 = tokens[2]
                
                v1 = roman_to_int(s1)
                v2 = roman_to_int(s2)
                
                if v1 is None or v2 is None:
                    output_lines.append("ERR")
                    continue
                
                total = v1 + v2
                
                if total < 1 or total > 3999:
                    output_lines.append("ERR")
                    continue
                
                result = int_to_roman(total)
                if result is None:
                    output_lines.append("ERR")
                else:
                    output_lines.append(result)
                    
            else:
                output_lines.append("ERR")
                
        except Exception:
            output_lines.append("ERR")
    
    for line in output_lines:
        print(line)


if __name__ == "__main__":
    main()
