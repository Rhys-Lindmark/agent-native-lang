import sys

def encode(s):
    if not s:
        return ""
    
    result = []
    i = 0
    while i < len(s):
        char = s[i]
        count = 0
        while i < len(s) and s[i] == char:
            count += 1
            i += 1
        result.append(f"{count}{char}")
    return "".join(result)

def decode(s):
    if not s:
        return ""
    
    result = []
    i = 0
    n = len(s)
    
    while i < n:
        # Extract count
        start_idx = i
        while i < n and s[i].isdigit():
            i += 1
        
        num_str = s[start_idx:i]
        
        # Validation: Count must exist, no leading zeros (unless it is just '0', 
        # but the task says count >= 1), and must be followed by a letter.
        if not num_str:
            return "ERR"
        if num_str[0] == '0':
            return "ERR"
        
        # Check if we reached end of string without a character
        if i >= n:
            return "ERR"
        
        char = s[i]
        if not char.isalpha():
            return "ERR"
        
        try:
            count = int(num_str)
            if count < 1:
                return "ERR"
        except ValueError:
            return "ERR"
            
        result.append(char * count)
        i += 1
        
    return "".join(result)

def main():
    # Read from stdin line by line
    for line in sys.stdin:
        line = line.rstrip('\r\n')
        if not line.strip() and not line.startswith('E ') and not line.startswith('D '):
            # Skip completely empty lines, but keep lines that start with command 
            # even if the string part is empty.
            if not line:
                continue
        
        if not line:
            continue

        # Split into command and string
        # Using split(' ', 1) to handle empty strings after the command
        parts = line.split(' ', 1)
        if len(parts) < 2:
            # This handles cases where there is just 'E' or 'D' without a space
            # Based on "E <s>", we expect at least one space.
            # If the line is just "E", we treat s as empty.
            cmd = parts[0]
            s = ""
        else:
            cmd, s = parts

        if cmd == 'E':
            print(encode(s))
        elif cmd == 'D':
            print(decode(s))
        else:
            # Ignore lines that don't start with E or D
            continue

if __name__ == "__main__":
    main()

