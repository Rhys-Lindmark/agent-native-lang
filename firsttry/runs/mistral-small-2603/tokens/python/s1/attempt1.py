import sys
import re

def tokenize_line(line, line_no):
    pos = 0
    length = len(line)
    tokens = []

    def error_at(col, msg):
        print(f"ERR {col}")
        return True

    def skip_whitespace():
        nonlocal pos
        while pos < length and line[pos] in ' \t':
            pos += 1

    def try_match(pattern):
        nonlocal pos
        match = re.match(pattern, line[pos:])
        if match:
            text = match.group(0)
            pos += len(text)
            return text
        return None

    while pos < length:
        skip_whitespace()
        if pos >= length:
            break

        col = pos + 1

        # Try longest operators first
        op = try_match(r'==|!=|<=|>=|&&|\|\||[+\-*/<>=!(){}]|;')
        if op is not None:
            tokens.append(f"OP:{op}")
            continue

        # ID
        id_text = try_match(r'[A-Za-z_][A-Za-z0-9_]*')
        if id_text is not None:
            tokens.append(f"ID:{id_text}")
            continue

        # INT
        int_text = try_match(r'[0-9]+')
        if int_text is not None:
            # Check if followed by letter or underscore (illegal)
            if pos < length and (line[pos].isalpha() or line[pos] == '_'):
                return error_at(col, "digit followed by letter")
            tokens.append(f"INT:{int_text}")
            continue

        # STR
        if line[pos] == '"':
            start_col = col
            start_pos = pos
            pos += 1
            str_content = ['"']
            error = False

            while pos < length:
                if line[pos] == '\\':
                    if pos + 1 >= length:
                        error = True
                        break
                    next_char = line[pos + 1]
                    if next_char in ['"', '\\', 'n', 't']:
                        str_content.append('\\')
                        str_content.append(next_char)
                        pos += 2
                    else:
                        error = True
                        break
                elif line[pos] == '"':
                    str_content.append('"')
                    pos += 1
                    break
                else:
                    str_content.append(line[pos])
                    pos += 1
            else:
                error = True

            if error:
                return error_at(start_col, "unterminated string or invalid escape")

            tokens.append(f"STR:{''.join(str_content)}")
            continue

        # Any other character is an error
        return error_at(col, "unexpected character")

    if tokens:
        print(' '.join(tokens))
    return False

def main():
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        if tokenize_line(line, 0):
            break

if __name__ == '__main__':
    main()
