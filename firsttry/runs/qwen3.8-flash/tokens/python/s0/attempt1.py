import sys

def tokenize_line(line: str):
    """Tokenize a single line. Returns either a list of (KIND, text) tuples or None if error."""
    tokens = []
    i = 0
    n = len(line)
    
    while i < n:
        # Skip spaces and tabs
        if line[i] in (' ', '\t'):
            i += 1
            continue
        
        col = i + 1  # 1-based column
        
        ch = line[i]
        
        # ID: starts with letter or underscore
        if ch.isalpha() and ord(ch) < 128 or ch == '_':
            start = i
            i += 1
            while i < n and (line[i].isalnum() and ord(line[i]) < 128 or line[i] == '_'):
                i += 1
            tokens.append(('ID', line[start:i]))
            continue
        
        # INT: starts with digit
        if ch.isdigit():
            start = i
            while i < n and line[i].isdigit():
                i += 1
            # Check if immediately followed by ASCII letter or _
            if i < n and ((line[i].isalpha() and ord(line[i]) < 128) or line[i] == '_'):
                return None, col
            tokens.append(('INT', line[start:i]))
            continue
        
        # STR: starts with "
        if ch == '"':
            start = i
            i += 1  # skip opening quote
            found_close = False
            while i < n:
                c = line[i]
                if c == '\\':
                    # Check escape
                    if i + 1 >= n:
                        # Backslash at end, missing closing quote -> error at opening quote's column
                        return None, col
                    next_c = line[i + 1]
                    if next_c not in ('"', '\\', 'n', 't'):
                        # Invalid escape: error at backslash's column
                        return None, i + 1
                    i += 2  # skip backslash and escaped char
                elif c == '"':
                    found_close = True
                    i += 1  # include closing quote
                    break
                else:
                    i += 1
            
            if not found_close:
                # Missing closing quote: error at opening quote's column
                return None, col
            
            tokens.append(('STR', line[start:i]))
            continue
        
        # OP: longest match
        ops_two = ['==', '!=', '<=', '>=', '&&', '||']
        ops_one = ['+', '-', '*', '/', '<', '>', '=', '!', '(', ')', '{', '}', ';']
        
        matched = False
        if i + 1 < n:
            two_char = line[i:i+2]
            if two_char in ops_two:
                tokens.append(('OP', two_char))
                i += 2
                matched = True
        
        if not matched:
            one_char = line[i]
            if one_char in ops_one:
                tokens.append(('OP', one_char))
                i += 1
                matched = True
        
        if not matched:
            # Any other character is an error
            return None, col
    
    return tokens, None


def main():
    for line in sys.stdin:
        # Remove trailing newline but keep everything else
        line = line.rstrip('\n\r')
        
        # Skip lines that are empty or contain only spaces and tabs
        stripped = line.replace(' ', '').replace('\t', '')
        if stripped == '':
            continue
        
        result, err_col = tokenize_line(line)
        
        if result is None:
            print(f"ERR {err_col}")
        else:
            parts = [f"{kind}:{text}" for kind, text in result]
            print(' '.join(parts))


if __name__ == '__main__':
    main()
