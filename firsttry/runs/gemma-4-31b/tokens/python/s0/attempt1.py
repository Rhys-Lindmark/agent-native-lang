import sys
import re

def tokenize_line(line):
    # Skip lines that are empty or contain only spaces and tabs
    if not line or line.strip(' \t') == '':
        return None

    pos = 0
    tokens = []
    n = len(line)

    while pos < n:
        # Skip spaces and tabs
        if line[pos] in ' \t':
            pos += 1
            continue

        char = line[pos]
        col = pos + 1

        # ID: ASCII letter or _, then letters, digits, _
        if char.isalpha() or char == '_':
            start = pos
            while pos < n and (line[pos].isalnum() or line[pos] == '_'):
                pos += 1
            tokens.append(f"ID:{line[start:pos]}")
            continue

        # INT: digits 0-9
        if char.isdigit():
            start = pos
            while pos < n and line[pos].isdigit():
                pos += 1
            # Error if immediately followed by letter or _
            if pos < n and (line[pos].isalpha() or line[pos] == '_'):
                return f"ERR {col}"
            tokens.append(f"INT:{line[start:pos]}")
            continue

        # STR: " ... "
        if char == '"':
            start = pos
            pos += 1 # skip opening quote
            while pos < n:
                if line[pos] == '\\':
                    if pos + 1 < n and line[pos + 1] in '"\\nt':
                        pos += 2
                    else:
                        return f"ERR {pos + 1}"
                elif line[pos] == '"':
                    pos += 1
                    tokens.append(f"STR:{line[start:pos]}")
                    break
                else:
                    pos += 1
            else:
                # Missing closing quote
                return f"ERR {start + 1}"
            continue

        # OP: Longest match
        # 2-char operators
        two_char_ops = ("==", "!=", "<=", ">=", "&&", "||")
        found_op = False
        if pos + 1 < n:
            pair = line[pos:pos+2]
            if pair in two_char_ops:
                tokens.append(f"OP:{pair}")
                pos += 2
                found_op = True
        
        if not found_op:
            # 1-char operators
            one_char_ops = "+-*/<>=!(){};"
            if char in one_char_ops:
                tokens.append(f"OP:{char}")
                pos += 1
                found_op = True
        
        if found_op:
            continue

        # Any other character is an error
        return f"ERR {col}"

    return " ".join(tokens)

def main():
    # Read from stdin line by line
    for line in sys.stdin:
        # Remove trailing newline character
        line = line.rstrip('\r\n')
        result = tokenize_line(line)
        if result is not None:
            print(result)

if __name__ == "__main__":
    main()

