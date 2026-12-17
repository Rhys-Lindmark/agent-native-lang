import sys


def tokenize_line(line):
    """Tokenize one line. Returns list of (kind, text) or ('ERR', column)."""
    tokens = []
    i = 0
    n = len(line)
    while i < n:
        c = line[i]
        # Skip spaces and tabs
        if c == ' ' or c == '\t':
            i += 1
            continue
        # ID
        if c.isascii() and (c.isalpha() or c == '_'):
            j = i + 1
            while j < n and line[j].isascii() and (line[j].isalnum() or line[j] == '_'):
                j += 1
            tokens.append(('ID', line[i:j]))
            i = j
            continue
        # INT
        if c.isascii() and c.isdigit():
            j = i + 1
            while j < n and line[j].isascii() and line[j].isdigit():
                j += 1
            if j < n and line[j].isascii() and (line[j].isalpha() or line[j] == '_'):
                return ('ERR', i + 1)
            tokens.append(('INT', line[i:j]))
            i = j
            continue
        # STR
        if c == '"':
            start = i
            j = i + 1
            ok = False
            while j < n:
                ch = line[j]
                if ch == '\\':
                    if j + 1 < n:
                        nxt = line[j + 1]
                        if nxt in ('"', '\\', 'n', 't'):
                            j += 2
                            continue
                        else:
                            return ('ERR', j + 1)
                    else:
                        # backslash at end, missing escape char -> error at backslash
                        return ('ERR', j + 1)
                elif ch == '"':
                    j += 1
                    ok = True
                    break
                else:
                    j += 1
            if not ok:
                return ('ERR', start + 1)
            tokens.append(('STR', line[start:j]))
            i = j
            continue
        # OP - longest match
        two = line[i:i+2]
        if two in ('==', '!=', '<=', '>=', '&&', '||'):
            tokens.append(('OP', two))
            i += 2
            continue
        if c in '+-*/<>=!(){};':
            tokens.append(('OP', c))
            i += 1
            continue
        # Any other character
        return ('ERR', i + 1)
    return tokens


def format_tokens(tokens):
    return ' '.join(f'{k}:{t}' for k, t in tokens)


def process_line(line):
    stripped = line.rstrip('\n')
    if stripped.strip(' \t') == '':
        return None  # skip
    result = tokenize_line(stripped)
    if isinstance(result, tuple) and result[0] == 'ERR':
        return f'ERR {result[1]}'
    return format_tokens(result)


def selftest():
    # Basic tokens
    assert tokenize_line('x = 12 + y;') == [
        ('ID', 'x'), ('OP', '='), ('INT', '12'), ('OP', '+'), ('ID', 'y'), ('OP', ';')
    ]
    assert tokenize_line('if (a <= b) { s = "hi\\n"; }') == [
        ('ID', 'if'), ('OP', '('), ('ID', 'a'), ('OP', '<='), ('ID', 'b'),
        ('OP', ')'), ('OP', '{'), ('ID', 's'), ('OP', '='), ('STR', '"hi\\n"'),
        ('OP', ';'), ('OP', '}')
    ]
    # INT followed by letter -> error at first digit
    assert tokenize_line('z = 3k') == ('ERR', 5)
    # INT followed by underscore -> error
    assert tokenize_line('12_a') == ('ERR', 1)
    # ID with underscore and digits
    assert tokenize_line('_a1b') == [('ID', '_a1b')]
    assert tokenize_line('Abc_123') == [('ID', 'Abc_123')]
    # Single digit INT
    assert tokenize_line('0') == [('INT', '0')]
    # Two-char operators
    for op in ['==', '!=', '<=', '>=', '&&', '||']:
        assert tokenize_line(op) == [('OP', op)]
    # Single-char operators
    for op in '+-*/<>=!(){};':
        assert tokenize_line(op) == [('OP', op)]
    # Longest match: '=' vs '=='
    assert tokenize_line('==') == [('OP', '==')]
    assert tokenize_line('=') == [('OP', '=')]
    assert tokenize_line('<=>') == [('OP', '<='), ('OP', '>')]
    # STR with escapes
    assert tokenize_line('"a\\"b"') == [('STR', '"a\\"b"')]
    assert tokenize_line('"a\\\\b"') == [('STR', '"a\\\\b"')]
    assert tokenize_line('"a\\tb"') == [('STR', '"a\\tb"')]
    assert tokenize_line('""') == [('STR', '""')]
    # STR bad escape
    assert tokenize_line('"a\\qb"') == ('ERR', 3)
    # STR missing closing quote -> error at opening quote
    assert tokenize_line('"abc') == ('ERR', 1)
    assert tokenize_line('x = "abc') == ('ERR', 5)
    # STR backslash at end
    assert tokenize_line('"a\\') == ('ERR', 3)
    # Other char error
    assert tokenize_line('@') == ('ERR', 1)
    assert tokenize_line('a @ b') == ('ERR', 3)
    assert tokenize_line('#') == ('ERR', 1)
    # Column with tabs/spaces
    assert tokenize_line('  @') == ('ERR', 3)
    assert tokenize_line('\t@') == ('ERR', 2)
    # Skip empty/whitespace lines
    assert process_line('') is None
    assert process_line('   ') is None
    assert process_line('\t \t') is None
    # process_line formats
    assert process_line('x = 1;') == 'ID:x OP:= INT:1 OP:;'
    assert process_line('3k') == 'ERR 1'
    # Empty token list for non-skipped line? A line with only spaces is skipped.
    assert process_line('  ') is None


def main():
    out = []
    for line in sys.stdin:
        r = process_line(line)
        if r is not None:
            out.append(r)
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == '__main__':
    main()
