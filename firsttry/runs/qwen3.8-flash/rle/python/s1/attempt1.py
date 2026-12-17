import sys

def encode(s: str) -> str:
    if not s:
        return ""
    result = []
    current_char = s[0]
    count = 1
    for c in s[1:]:
        if c == current_char:
            count += 1
        else:
            result.append(f"{count}{current_char}")
            current_char = c
            count = 1
    result.append(f"{count}{current_char}")
    return "".join(result)

def decode(s: str) -> str:
    # A valid encoding is a sequence of zero or more <count><letter> pairs
    # where count is a decimal integer >= 1 with no leading zeros.
    # If s is empty, it's valid and decodes to empty string.
    if not s:
        return ""
    
    i = 0
    n = len(s)
    result = []
    
    while i < n:
        # Parse count (digits)
        if not s[i].isdigit():
            return "ERR"
        
        # Check for leading zeros: if the first digit is '0', it's invalid
        # because count must be >= 1 with no leading zeros.
        # So if we see '0' at the start of a number, it's invalid.
        if s[i] == '0':
            return "ERR"
        
        j = i
        while j < n and s[j].isdigit():
            j += 1
        
        # Now s[i:j] is the digit string for the count
        count_str = s[i:j]
        # Convert to int - since no leading zeros and all digits, this is safe
        count = int(count_str)
        
        # After digits, we need a letter
        if j >= n:
            return "ERR"
        
        char = s[j]
        if not ('A' <= char <= 'Z' or 'a' <= char <= 'z'):
            return "ERR"
        
        result.append(char * count)
        i = j + 1
    
    return "".join(result)

def main():
    lines = sys.stdin.read().splitlines()
    output_lines = []
    
    for line in lines:
        # Skip completely empty lines
        if not line:
            continue
        
        # Line format: "<command> <s>" where command is E or D
        # There must be at least one space separating command from s
        # But s can be empty, so we need to handle carefully
        
        # Find the first space
        space_idx = line.find(' ')
        if space_idx == -1:
            # No space found - invalid format? 
            # The problem says each input line is "E <s>" or "D <s>"
            # So there should always be a space. If not, treat as error?
            # Let's check: if the line doesn't have proper format, what to do?
            # The problem doesn't specify handling malformed command lines explicitly,
            # but says "Each input line is `E <s>` or `D <s>`". 
            # I'll assume well-formed commands except possibly empty s after space.
            # If no space, skip or error? Let's print ERR for safety on invalid structure.
            output_lines.append("ERR")
            continue
        
        cmd = line[:space_idx]
        s = line[space_idx+1:]
        
        if cmd == 'E':
            encoded = encode(s)
            output_lines.append(encoded)
        elif cmd == 'D':
            decoded = decode(s)
            output_lines.append(decoded)
        else:
            # Unknown command
            output_lines.append("ERR")
    
    for out in output_lines:
        print(out)

if __name__ == "__main__":
    main()
