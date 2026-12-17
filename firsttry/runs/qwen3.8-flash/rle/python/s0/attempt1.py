import sys

def encode(s: str) -> str:
    """Run-length encode a string of letters."""
    if not s:
        return ""
    
    result = []
    current_char = s[0]
    count = 1
    
    for i in range(1, len(s)):
        if s[i] == current_char:
            count += 1
        else:
            result.append(f"{count}{current_char}")
            current_char = s[i]
            count = 1
    
    # Append the last run
    result.append(f"{count}{current_char}")
    
    return "".join(result)

def decode(s: str) -> str | None:
    """
    Decode a run-length encoded string.
    Returns the decoded string if valid, or None if invalid (which should print ERR).
    """
    if not s:
        return ""
    
    result = []
    i = 0
    n = len(s)
    
    while i < n:
        # Parse digits for count
        start_digit = i
        while i < n and s[i].isdigit():
            i += 1
        
        # If no digits found, it's invalid (e.g., starts with letter)
        if i == start_digit:
            return None
        
        digit_str = s[start_digit:i]
        
        # Check for leading zeros (invalid per spec: "no leading zeros")
        if len(digit_str) > 1 and digit_str[0] == '0':
            return None
        
        try:
            count = int(digit_str)
        except ValueError:
            return None
        
        # Count must be >= 1
        if count < 1:
            return None
        
        # After digits, we need exactly one letter
        if i >= n:
            return None
        
        char = s[i]
        
        # Must be an ASCII letter A-Z or a-z
        if not (('A' <= char <= 'Z') or ('a' <= char <= 'z')):
            return None
        
        i += 1
        
        result.append(char * count)
    
    return "".join(result)

def main():
    output_lines = []
    
    for line in sys.stdin:
        # Remove trailing newline but keep other whitespace as-is from the rest of line
        line = line.rstrip('\n\r')
        
        # Skip completely empty lines
        if not line:
            continue
        
        # Split into command and rest
        # Format: "E <s>" or "D <s>" where <s> is everything after the first space
        parts = line.split(' ', 1)
        
        if len(parts) != 2:
            # Malformed line? The spec says each input line is "E <s>" or "D <s>"
            # But to be safe, if there's no space, treat as error or skip?
            # Let's assume well-formed input per spec, but handle gracefully.
            # If no space, it doesn't match E or D pattern properly.
            # For now, let's just skip or print ERR depending on interpretation.
            # Since spec says "Each input line is `E <s>` or `D <s>`", we can assume format holds.
            # If somehow malformed, let's output nothing or ERR? Let's go with skipping non-matching.
            continue
        
        cmd = parts[0]
        s = parts[1]
        
        if cmd == 'E':
            encoded = encode(s)
            output_lines.append(encoded)
        elif cmd == 'D':
            decoded = decode(s)
            if decoded is None:
                output_lines.append("ERR")
            else:
                output_lines.append(decoded)
        else:
            # Unknown command - spec doesn't mention this case.
            # We'll ignore or could print ERR. Let's ignore since spec says only E/D.
            pass
    
    # Print all output lines
    for out_line in output_lines:
        print(out_line)

if __name__ == "__main__":
    main()
