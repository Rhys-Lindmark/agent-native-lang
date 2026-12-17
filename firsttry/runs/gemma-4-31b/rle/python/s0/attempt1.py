import sys
import re

def encode(s):
    if not s:
        return ""
    
    result = []
    i = 0
    n = len(s)
    while i < n:
        char = s[i]
        count = 0
        while i < n and s[i] == char:
            count += 1
            i += 1
        result.append(f"{count}{char}")
    return "".join(result)

def decode(s):
    if not s:
        return ""
    
    # Regex explanation:
    # ^([1-9][0-9]*[a-zA-Z])*$
    # [1-9][0-9]* : Number starting with 1-9 (no leading zeros)
    # [a-zA-Z]    : A single ASCII letter
    # ()*         : Zero or more repetitions of the pair
    if not re.fullmatch(r"([1-9][0-9]*[a-zA-Z])*", s):
        return "ERR"
    
    # Find all pairs of (number, character)
    pairs = re.findall(r"([1-9][0-9]*)([a-zA-Z])", s)
    result = []
    for count_str, char in pairs:
        result.append(char * int(count_str))
    
    return "".join(result)

def main():
    # Read from stdin line by line
    for line in sys.stdin:
        line = line.rstrip('\n\r')
        if not line:
            continue
        
        # Split by the first space found
        parts = line.split(' ', 1)
        if len(parts) < 1:
            continue
            
        command = parts[0]
        # Handle cases where the string 's' might be empty
        s = parts[1] if len(parts) > 1 else ""
        
        if command == 'E':
            print(encode(s))
        elif command == 'D':
            print(decode(s))

if __name__ == "__main__":
    main()
