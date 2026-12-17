import sys


def tokenize_line(line):
    """Return list of (kind, text) or ('ERR', column)."""
    tokens = []
    i = 0
    n = len(line)

    def is_letter(c):
        return ('A' <= c <= 'Z') or ('a' <= c <= 'z')

    def is_digit(c):
        return '0' <= c <= '9'

    def is_ident_start(c):
        return is_letter(c) or c == '_'

    def is_ident_cont(c):
        return is_letter(c) or is_digit(c) or c == '_'

    while i < n:
        c = line[i]
        if c == ' ' or c == '\t':
            i += 1
            continue

        if is_ident_start(c):
            j = i + 1
            while j < n and is_ident_cont(line[j]):
                j += 1
            tokens.append(('ID', line[i:j]))
            i = j
            continue

        if is_digit(c):
            j = i
            while j < n and is_digit(line[j]):
                j += 1
            if j < n and (is_letter(line[j]) or line[j] == '_'):
                return [('ERR', i + 1)]
            tokens.append(('INT', line[i:j]))
            i = j
            continue

        if c == '"':
            start = i
            j = i + 1
            ok = False
            while j < n:
                ch = line[j]
                if ch == '\\':
                    if j + 1 >= n:
                        return [('ERR', start + 1)]
                    nxt = line[j + 1]
                    if nxt in ('"', '\\', 'n', 't'):
                        j += 2
                        continue
                    else:
                        return [('ERR', j + 1)]
                elif ch == '"':
                    j += 1
                    ok = True
                    break
                else:
                    j += 1
            if not ok:
                return [('ERR', start + 1)]
            tokens.append(('STR', line[start:j]))
            i = j
            continue

        # Operators
        two = line[i:i+2]
        if two in ('==', '!=', '<=', '>=', '&&', '||'):
            tokens.append(('OP', two))
            i += 2
            continue
        if c in '+-*/<>=!(){};':
            tokens.append(('OP', c))
            i += 1
            continue

        return [('ERR', i + 1)]

    return tokens


def format_tokens(tokens):
    if len(tokens) == 1 and tokens[0][0] == 'ERR':
        return 'ERR %d' % tokens[0][1]
    return ' '.join('%s:%s' % (k, t) for k, t in tokens)


def selftest():
    # ID rules
    assert tokenize_line('abc') == [('ID', 'abc')]
    assert tokenize_line('_x1') == [('ID', '_x1')]
    assert tokenize_line('A_9z') == [('ID', 'A_9z')]
    # INT rules
    assert tokenize_line('0') == [('INT', '0')]
    assert tokenize_line('123') == [('INT', '123')]
    assert tokenize_line('3k') == [('ERR', 1)]
    assert tokenize_line('12_') == [('ERR', 1)]
    # STR rules
    assert tokenize_line('"hi"') == [('STR', '"hi"')]
    assert tokenize_line('"a\\n"') == [('STR', '"a\\n"')]
    assert tokenize_line('"a\\t"') == [('STR', '"a\\t"')]
    assert tokenize_line('"a\\\\"') == [('STR', '"a\\\\"')]
    assert tokenize_line('"a\\""') == [('STR', '"a\\""')]
    assert tokenize_line('"ab') == [('ERR', 1)]
    assert tokenize_line('"a\\x"') == [('ERR', 3)]
    assert tokenize_line('"a\\') == [('ERR', 1)]
    # OP rules
    assert tokenize_line('==') == [('OP', '==')]
    assert tokenize_line('!=') == [('OP', '!=')]
    assert tokenize_line('<=') == [('OP', '<=')]
    assert tokenize_line('>=') == [('OP', '>=')]
    assert tokenize_line('&&') == [('OP', '&&')]
    assert tokenize_line('||') == [('OP', '||')]
    assert tokenize_line('+') == [('OP', '+')]
    assert tokenize_line(';') == [('OP', ';')]
    # Longest match
    assert tokenize_line('a<=b') == [('ID', 'a'), ('OP', '<='), ('ID', 'b')]
    # Unknown char
    assert tokenize_line('@') == [('ERR', 1)]
    assert tokenize_line('a @') == [('ERR', 3)]
    # Mixed example
    assert tokenize_line('x = 12 + y;') == [
        ('ID', 'x'), ('OP', '='), ('INT', '12'), ('OP', '+'),
        ('ID', 'y'), ('OP', ';')
    ]
    # Format
    assert format_tokens([('ID', 'x'), ('OP', '=')]) == 'ID:x OP:='
    assert format_tokens([('ERR', 5)]) == 'ERR 5'


def main():
    out = []
    for line in sys.stdin:
        line = line.rstrip('\n')
        if line.strip(' \t') == '':
            continue
        out.append(format_tokens(tokenize_line(line)))
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == '__main__':
    main()
