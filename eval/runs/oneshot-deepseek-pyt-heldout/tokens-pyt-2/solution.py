import sys


def is_letter(c):
    return ('A' <= c <= 'Z') or ('a' <= c <= 'z')


def is_digit(c):
    return '0' <= c <= '9'


def is_ident_start(c):
    return is_letter(c) or c == '_'


def is_ident_cont(c):
    return is_letter(c) or is_digit(c) or c == '_'


TWO_CHAR_OPS = {'==', '!=', '<=', '>=', '&&', '||'}
ONE_CHAR_OPS = set('+-*/<>=!(){};')


def tokenize_line(line):
    """Return list of (kind, text) tokens, or raise ValueError(column)."""
    tokens = []
    i = 0
    n = len(line)
    while i < n:
        c = line[i]
        if c == ' ' or c == '\t':
            i += 1
            continue
        if is_ident_start(c):
            start = i
            i += 1
            while i < n and is_ident_cont(line[i]):
                i += 1
            tokens.append(('ID', line[start:i]))
            continue
        if is_digit(c):
            start = i
            while i < n and is_digit(line[i]):
                i += 1
            if i < n and is_ident_start(line[i]):
                raise ValueError(start + 1)
            tokens.append(('INT', line[start:i]))
            continue
        if c == '"':
            start = i
            i += 1
            while True:
                if i >= n:
                    raise ValueError(start + 1)
                ch = line[i]
                if ch == '"':
                    i += 1
                    break
                if ch == '\\':
                    if i + 1 >= n:
                        raise ValueError(i + 1)
                    nxt = line[i + 1]
                    if nxt not in ('"', '\\', 'n', 't'):
                        raise ValueError(i + 1)
                    i += 2
                else:
                    i += 1
            tokens.append(('STR', line[start:i]))
            continue
        if i + 1 < n and line[i:i + 2] in TWO_CHAR_OPS:
            tokens.append(('OP', line[i:i + 2]))
            i += 2
            continue
        if c in ONE_CHAR_OPS:
            tokens.append(('OP', c))
            i += 1
            continue
        raise ValueError(i + 1)
    return tokens


def process_line(line):
    if line.strip(' \t') == '':
        return None
    try:
        tokens = tokenize_line(line)
    except ValueError as e:
        return 'ERR ' + str(e.args[0])
    return ' '.join(k + ':' + t for k, t in tokens)


def selftest():
    # ID rules
    assert tokenize_line("abc_123") == [('ID', 'abc_123')]
    assert tokenize_line("_x") == [('ID', '_x')]
    assert tokenize_line("a") == [('ID', 'a')]
    # INT rules
    assert tokenize_line("0") == [('INT', '0')]
    assert tokenize_line("123") == [('INT', '123')]
    try:
        tokenize_line("3k")
        assert False
    except ValueError as e:
        assert e.args[0] == 1
    # STR rules
    assert tokenize_line('"hi\\n"') == [('STR', '"hi\\n"')]
    assert tokenize_line('""') == [('STR', '""')]
    assert tokenize_line('"a\\"b"') == [('STR', '"a\\"b"')]
    assert tokenize_line('"a\\\\b"') == [('STR', '"a\\\\b"')]
    assert tokenize_line('"a\\tb"') == [('STR', '"a\\tb"')]
    try:
        tokenize_line('"abc')
        assert False
    except ValueError as e:
        assert e.args[0] == 1
    try:
        tokenize_line('"a\\qb"')
        assert False
    except ValueError as e:
        assert e.args[0] == 3
    # OP rules
    assert tokenize_line("== != <= >= && ||") == [
        ('OP', '=='), ('OP', '!='), ('OP', '<='), ('OP', '>='),
        ('OP', '&&'), ('OP', '||')]
    # Single-char ops: note '=' '<' '>' '!' are also prefixes of two-char ops,
    # so test them in isolation (with separators that force single-char match).
    assert tokenize_line("+ - * / < > = ! ( ) { } ;") == [
        ('OP', '+'), ('OP', '-'), ('OP', '*'), ('OP', '/'),
        ('OP', '<'), ('OP', '>'), ('OP', '='), ('OP', '!'),
        ('OP', '('), ('OP', ')'), ('OP', '{'), ('OP', '}'), ('OP', ';')]
    # Longest match
    assert tokenize_line("===") == [('OP', '=='), ('OP', '=')]
    # Unknown char
    try:
        tokenize_line("a @ b")
        assert False
    except ValueError as e:
        assert e.args[0] == 3
    # Whitespace skipping (spaces and tabs)
    assert tokenize_line(" \t x \t = \t 1") == [
        ('ID', 'x'), ('OP', '='), ('INT', '1')]
    # Column positions with tabs
    try:
        tokenize_line("\t\t@")
        assert False
    except ValueError as e:
        assert e.args[0] == 3
    # process_line skips blank/whitespace-only lines
    assert process_line("") is None
    assert process_line("   ") is None
    assert process_line("\t \t") is None
    # process_line output format
    assert process_line("x = 12 + y;") == "ID:x OP:= INT:12 OP:+ ID:y OP:;"
    assert process_line("z = 3k") == "ERR 5"
    # Example lines
    assert process_line('if (a <= b) { s = "hi\\n"; }') == (
        'ID:if OP:( ID:a OP:<= ID:b OP:) OP:{ ID:s OP:= '
        'STR:"hi\\n" OP:; OP:}')
    # Error at first digit's column, not letter's
    try:
        tokenize_line("ab 12x")
        assert False
    except ValueError as e:
        assert e.args[0] == 4
    # Backslash at end of line inside string
    try:
        tokenize_line('"a\\')
        assert False
    except ValueError as e:
        assert e.args[0] == 3
    # Unclosed quote after valid escape
    try:
        tokenize_line('"a\\n')
        assert False
    except ValueError as e:
        assert e.args[0] == 1


if __name__ == "__main__":
    selftest()
    out = []
    for raw in sys.stdin:
        line = raw.rstrip('\n')
        if line.endswith('\r'):
            line = line[:-1]
        res = process_line(line)
        if res is not None:
            out.append(res)
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')
