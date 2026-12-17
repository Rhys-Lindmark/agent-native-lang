import sys
import re

def tokenize():
    # Define the operators sorted by length descending to ensure longest match
    ops_long = ['==', '!=', '<=', '>=', '&&', '||']
    ops_short = ['+', '-', '*', '/', '<', '>', '=', '!', '(', ')', '{', '}', ';']
    
    # Combine all operators into a regex pattern
    # Escape special regex characters in the operator list
    all_ops = sorted(ops_long + ops_short, key=len, reverse=True)
    op_pattern = '|'.join(re.escape(op) for op in all_ops)

    for line in sys.stdin:
        line = line.rstrip('\r\n')
        # Skip empty lines or lines with only spaces and tabs
        if not line or line.isspace() and all(c in ' \t' for c in line):
            continue
            
        col = 0
        tokens = []
        error = None
        
        while col < len(line):
            # Skip whitespace
            if line[col] in ' \t':
                col += 1
                continue
            
            # Try ID: [A-Za-z_][A-Za-z0-9_]*
            if re.match(r'[A-Za-z_]', line[col]):
                match = re.match(r'[A-Za-z_][A-Za-z0-9_]*', line[col:])
                tokens.append(f"ID:{match.group()}")
                col += match.end()
                continue
            
            # Try INT: [0-9]+
            if re.match(r'[0-9]', line[col]):
                match = re.match(r'[0-9]+', line[col:])
                text = match.group()
                end_pos = col + len(text)
                # Error if followed immediately by letter or underscore
                if end_pos < len(line) and (re.match(r'[A-Za-z_]', line[end_pos])):
                    error = col + 1
                    break
                tokens.append(f"INT:{text}")
                col = end_pos
                continue
                
            # Try STR: " ... "
            if line[col] == '"':
                start_col = col + 1
                content = '"'
                curr = col + 1
                found_close = False
                while curr < len(line):
                    if line[curr] == '\\':
                        if curr + 1 < len(line) and line[curr+1] in '"\\nt':
                            content += line[curr:curr+2]
                            curr += 2
                        else:
                            # Error at the backslash's column
                            error = curr + 1
                            break
                    elif line[curr] == '"':
                        content += '"'
                        found_close = True
                        curr += 1
                        break
                    else:
                        content += line[curr]
                        curr += 1
                
                if error:
                    break
                if not found_close:
                    error = start_col
                    break
                
                tokens.append(f"STR:{content}")
                col = curr
                continue

            # Try OP: Longest match
            op_match = re.match(op_pattern, line[col:])
            if op_match:
                tokens.append(f"OP:{op_match.group()}")
                col += op_match.end()
                continue
            
            # Any other character is an error
            error = col + 1
            break
            
        if error:
            print(f"ERR {error}")
        else:
            print(" ".join(tokens))

if __name__ == "__main__":
    tokenize()

