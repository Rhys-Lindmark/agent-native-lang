import sys


def tokenize(line):
    """Tokenize one line. Return list of (kind, text) or ('ERR', column)."""
    tokens = []
    i = 0
    n = len(line)
    while i < n:
        c = line[i]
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
        if c.isdigit():
            j = i + 1
            while j < n and line[j].isdigit():
                j += 1
            if j < n and line[j].isascii() and (line[j].isalpha() or line[j] == '_'):
                return [('ERR', i + 1)]
            tokens.append(('INT', line[i:j]))
            i = j
            continue
        # STR
        if c == '"':
            j = i + 1
            ok = False
            while j < n:
                ch = line[j]
                if ch == '\\':
                    if j + 1 < n and line[j + 1] in '"\\nt':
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
                return [('ERR', i + 1)]
            tokens.append(('STR', line[i:j]))
            i = j
            continue
        # OP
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


def process(lines):
    out = []
    for line in lines:
        if line.strip(' \t') == '':
            continue
        toks = tokenize(line)
        if len(toks) == 1 and toks[0][0] == 'ERR':
            out.append('ERR %d' % toks[0][1])
        else:
            out.append(' '.join('%s:%s' % (k, t) for k, t in toks))
    return out


def selftest():
    assert tokenize('x = 12 + y;') == [
        ('ID', 'x'), ('OP', '='), ('INT', '12'), ('OP', '+'), ('ID', 'y'), ('OP', ';')]
    assert tokenize('if (a <= b) { s = "hi\\n"; }') == [
        ('ID', 'if'), ('OP', '('), ('ID', 'a'), ('OP', '<='), ('ID', 'b'),
        ('OP', ')'), ('OP', '{'), ('ID', 's'), ('OP', '='),
        ('STR', '"hi\\n"'), ('OP', ';'), ('OP', '}')]
    assert tokenize('z = 3k') == [('ERR', 5)]
    assert tokenize('') == []
    assert tokenize('   \t  ') == []
    assert tokenize('_abc123') == [('ID', '_abc123')]
    assert tokenize('A1_b') == [('ID', 'A1_b')]
    assert tokenize('0') == [('INT', '0')]
    assert tokenize('123') == [('INT', '123')]
    assert tokenize('12_') == [('ERR', 1)]
    assert tokenize('12a') == [('ERR', 1)]
    assert tokenize('"abc"') == [('STR', '"abc"')]
    assert tokenize('"a\\"b"') == [('STR', '"a\\"b"')]
    assert tokenize('"a\\\\b"') == [('STR', '"a\\\\b"')]
    assert tokenize('"a\\tb"') == [('STR', '"a\\tb"')]
    assert tokenize('"a\\nb"') == [('STR', '"a\\nb"')]
    assert tokenize('"a\\xb"') == [('ERR', 3)]
    assert tokenize('"abc') == [('ERR', 1)]
    assert tokenize('"a\\') == [('ERR', 3)]
    assert tokenize('==') == [('OP', '==')]
    assert tokenize('!=') == [('OP', '!=')]
    assert tokenize('<=') == [('OP', '<=')]
    assert tokenize('>=') == [('OP', '>=')]
    assert tokenize('&&') == [('OP', '&&')]
    assert tokenize('||') == [('OP', '||')]
    assert tokenize('+ - * / < > = ! ( ) { } ;') == [
        ('OP', '+'), ('OP', '-'), ('OP', '*'), ('OP', '/'), ('OP', '<'),
        ('OP', '>'), ('OP', '='), ('OP', '!'), ('OP', '('), ('OP', ')'),
        ('OP', '{'), ('OP', '}'), ('OP', ';')]
    assert tokenize('a==b') == [('ID', 'a'), ('OP', '=='), ('ID', 'b')]
    assert tokenize('@') == [('ERR', 1)]
    assert tokenize('a @ b') == [('ERR', 3)]
    assert tokenize('a\tb') == [('ID', 'a'), ('ID', 'b')]
    assert process(['x = 12 + y;', '', 'if (a <= b) { s = "hi\\n"; }', 'z = 3k']) == [
        'ID:x OP:= INT:12 OP:+ ID:y OP:;',
        'ID:if OP:( ID:a OP:<= ID:b OP:) OP:{ ID:s OP:= STR:"hi\\n" OP:; OP:}',
        'ERR 5']


if __name__ == "__main__":
    data = sys.stdin.read().split('\n')
    if data and data[-1] == '':
        data = data[:-1]
    for line in process(data):
        print(line)
