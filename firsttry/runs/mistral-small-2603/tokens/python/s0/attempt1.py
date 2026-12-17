import sys
import re

def tokenize_line(line):
    tokens = []
    pos = 0
    n = len(line)

    def error_at(col):
        return f"ERR {col}"

    def get_token():
        nonlocal pos
        while pos < n and line[pos] in ' \t':
            pos += 1
        if pos >= n:
            return None

        start = pos + 1
        col = pos + 1

        # ID
        if line[pos].isalpha() or line[pos] == '_':
            while pos < n and (line[pos].isalnum() or line[pos] == '_'):
                pos += 1
            token = line[start-1:pos]
            return ('ID', token)

        # INT
        elif line[pos].isdigit():
            while pos < n and line[pos].isdigit():
                pos += 1
            if pos < n and (line[pos].isalpha() or line[pos] == '_'):
                return error_at(col)
            token = line[start-1:pos]
            return ('INT', token)

        # STR
        elif line[pos] == '"':
            pos += 1
            parts = ['"']
            while pos < n:
                c = line[pos]
                if c == '"':
                    parts.append('"')
                    pos += 1
                    break
                elif c == '\\':
                    if pos + 1 >= n:
                        return error_at(col)
                    next_c = line[pos+1]
                    if next_c in '"\\nt':
                        parts.append('\\' + next_c)
                        pos += 2
                    else:
                        return error_at(col + (pos - start + 1))
                else:
                    parts.append(c)
                    pos += 1
            else:
                return error_at(col)
            token = ''.join(parts)
            return ('STR', token)

        # OP
        else:
            ops = ['==', '!=', '<=', '>=', '&&', '||', '+', '-', '*', '/', '<', '>', '=', '!', '(', ')', '{', '}', ';']
            matched = None
            for op in ops:
                if line.startswith(op, pos):
                    matched = op
                    pos += len(op)
                    break
            if matched is None:
                return error_at(col)
            return ('OP', matched)

    while pos < n:
        result = get_token()
        if isinstance(result, str):
            return result
        if result is None:
            break
        kind, text = result
        tokens.append(f"{kind}:{text}")

    return ' '.join(tokens)

def main():
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip() == '':
            continue
        result = tokenize_line(line)
        if isinstance(result, str):
            print(result)
        else:
            print(result)

if __name__ == '__main__':
    main()
