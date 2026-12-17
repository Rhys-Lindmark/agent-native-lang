import sys


def tokenize_line(line: str):
    """
    Tokenize a single line. Returns either a list of (KIND, text) tuples
    or ('ERR', column) where column is 1-based.
    """
    tokens = []
    i = 0
    n = len(line)

    while i < n:
        ch = line[i]

        # Skip spaces and tabs
        if ch == ' ' or ch == '\t':
            i += 1
            continue

        col = i + 1  # 1-based column

        # ID: starts with letter or underscore
        if ch.isalpha() or ch == '_':
            j = i
            while j < n and (line[j].isalnum() or line[j] == '_'):
                j += 1
            text = line[i:j]
            tokens.append(('ID', text))
            i = j
            continue

        # INT: one or more digits
        if ch.isdigit():
            j = i
            while j < n and line[j].isdigit():
                j += 1
            # Check if immediately followed by letter or underscore
            if j < n and (line[j].isalpha() or line[j] == '_'):
                return ('ERR', col)
            text = line[i:j]
            tokens.append(('INT', text))
            i = j
            continue

        # STR: double quote
        if ch == '"':
            start_col = col
            i += 1  # skip opening quote
            found_closing = False
            while i < n:
                c = line[i]
                if c == '"':
                    found_closing = True
                    i += 1  # skip closing quote
                    break
                elif c == '\\':
                    # Backslash escape
                    i += 1
                    if i >= n:
                        # Backslash at end of line, missing closing quote error at opening
                        return ('ERR', start_col)
                    esc_char = line[i]
                    if esc_char not in ('"', '\\', 'n', 't'):
                        return ('ERR', i)  # backslash's column (1-based, i is already incremented past backslash... wait)
                    # Actually, the error is at the backslash's column.
                    # The backslash was at position i-1 (after we did i+=1 for the backslash itself).
                    # Let me reconsider: when we see '\\', we record its column first.
                    i += 1
                else:
                    i += 1

            if not found_closing:
                return ('ERR', start_col)

            # Extract the full string token including quotes
            # We need to go back and get the exact source text from the original start
            # Let me redo this more carefully
            pass

    # I need to restructure the STR handling to capture the exact text properly.
    # Let me rewrite the function cleanly.
    return None


def tokenize_line(line: str):
    """
    Tokenize a single line. Returns either a list of (KIND, text) tuples
    or ('ERR', column) where column is 1-based.
    """
    tokens = []
    i = 0
    n = len(line)

    while i < n:
        ch = line[i]

        # Skip spaces and tabs
        if ch == ' ' or ch == '\t':
            i += 1
            continue

        col = i + 1  # 1-based column

        # ID: starts with ASCII letter or underscore
        if ch.isalpha() or ch == '_':
            j = i
            while j < n and (line[j].isalnum() or line[j] == '_'):
                j += 1
            text = line[i:j]
            tokens.append(('ID', text))
            i = j
            continue

        # INT: one or more digits
        if ch.isdigit():
            j = i
            while j < n and line[j].isdigit():
                j += 1
            # If immediately followed by letter or underscore -> error at first digit's column
            if j < n and (line[j].isalpha() or line[j] == '_'):
                return ('ERR', col)
            text = line[i:j]
            tokens.append(('INT', text))
            i = j
            continue

        # STR: double quote
        if ch == '"':
            start_idx = i
            i += 1  # move past opening quote
            valid = True
            closed = False
            while i < n:
                c = line[i]
                if c == '"':
                    closed = True
                    i += 1
                    break
                elif c == '\\':
                    backslash_col = i + 1
                    i += 1
                    if i >= n:
                        # Missing closing quote, error at opening quote's column
                        return ('ERR', start_idx + 1)
                    esc_char = line[i]
                    if esc_char not in ('"', '\\', 'n', 't'):
                        return ('ERR', backslash_col)
                    i += 1
                else:
                    i += 1

            if not closed:
                return ('ERR', start_idx + 1)

            text = line[start_idx:i]
            tokens.append(('STR', text))
            continue

        # OP: check multi-character operators first (longest match)
        op_multi = ['==', '!=', '<=', '>=', '&&', '||']
        matched_op = None
        for op in op_multi:
            if line[i:i+len(op)] == op:
                matched_op = op
                break

        if matched_op is not None:
            tokens.append(('OP', matched_op))
            i += len(matched_op)
            continue

        # Single character operators
        single_ops = set('+-*/<>=!(){};')
        if ch in single_ops:
            tokens.append(('OP', ch))
            i += 1
            continue

        # Any other character is an error
        return ('ERR', col)

    return tokens


def main():
    output_lines = []
    for line in sys.stdin:
        # Remove trailing newline/carriage return but keep other whitespace
        line = line.rstrip('\n\r')

        # Skip empty lines or lines with only spaces and tabs
        stripped = line.replace(' ', '').replace('\t', '')
        if stripped == '':
            continue

        result = tokenize_line(line)

        if isinstance(result, tuple) and result[0] == 'ERR':
            err_col = result[1]
            output_lines.append(f'ERR {err_col}')
        else:
            tokens = result
            parts = [f'{kind}:{text}' for kind, text in tokens]
            output_lines.append(' '.join(parts))

    for ol in output_lines:
        print(ol)


if __name__ == '__main__':
    main()
