import sys


def tokenize_line(line):
    """Tokenize a single line. Returns (tokens, error_column) where tokens is a
    list of (kind, text) and error_column is None or a 1-based column."""
    tokens = []
    i = 0
    n = len(line)
    ops2 = ("==", "!=", "<=", ">=", "&&", "||")
    ops1 = set("+-*/<>=!(){};")

    def is_alpha(c):
        return ('A' <= c <= 'Z') or ('a' <= c <= 'z')

    def is_digit(c):
        return '0' <= c <= '9'

    def is_id_start(c):
        return is_alpha(c) or c == '_'

    def is_id_cont(c):
        return is_alpha(c) or is_digit(c) or c == '_'

    while i < n:
        c = line[i]
        if c == ' ' or c == '\t':
            i += 1
            continue
        if is_id_start(c):
            j = i + 1
            while j < n and is_id_cont(line[j]):
                j += 1
            tokens.append(("ID", line[i:j]))
            i = j
            continue
        if is_digit(c):
            j = i
            while j < n and is_digit(line[j]):
                j += 1
            if j < n and is_id_start(line[j]):
                return tokens, i + 1
            tokens.append(("INT", line[i:j]))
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
                        return tokens, start + 1
                    esc = line[j + 1]
                    if esc in ('"', '\\', 'n', 't'):
                        j += 2
                        continue
                    else:
                        return tokens, j + 1
                elif ch == '"':
                    j += 1
                    ok = True
                    break
                else:
                    j += 1
            if not ok:
                return tokens, start + 1
            tokens.append(("STR", line[start:j]))
            i = j
            continue
        # operators
        if i + 1 < n and line[i:i+2] in ops2:
            tokens.append(("OP", line[i:i+2]))
            i += 2
            continue
        if c in ops1:
            tokens.append(("OP", c))
            i += 1
            continue
        return tokens, i + 1

    return tokens, None


def process(text):
    out = []
    for line in text.split('\n'):
        # Determine if line is empty or only spaces/tabs
        if all(ch in (' ', '\t') for ch in line):
            continue
        tokens, err = tokenize_line(line)
        if err is not None:
            out.append("ERR %d" % err)
        else:
            out.append(" ".join("%s:%s" % (k, t) for k, t in tokens))
    return "\n".join(out)


def selftest():
    # Empty / whitespace-only lines skipped
    assert process("") == ""
    assert process("   \t  ") == ""
    assert process("a\n\n  \nb") == "ID:a\nID:b"

    # ID tokens
    assert process("abc") == "ID:abc"
    assert process("_x1") == "ID:_x1"
    assert process("A_9z") == "ID:A_9z"

    # INT tokens
    assert process("123") == "INT:123"
    assert process("0") == "INT:0"

    # INT followed by letter -> error at first digit column
    assert process("3k") == "ERR 1"
    assert process("x = 3k") == "ERR 5"
    assert process(" 12a") == "ERR 2"

    # STR tokens
    assert process('"hi"') == 'STR:"hi"'
    assert process('"hi\\n"') == 'STR:"hi\\n"'
    assert process('"a\\\\b"') == 'STR:"a\\\\b"'
    assert process('"a\\"b"') == 'STR:"a\\"b"'
    assert process('"a\\tb"') == 'STR:"a\\tb"'

    # STR bad escape -> error at backslash column
    assert process('"a\\x"') == "ERR 3"
    assert process(' "\\q"') == "ERR 3"

    # STR missing closing quote -> error at opening quote column
    assert process('"abc') == "ERR 1"
    assert process('x = "abc') == "ERR 5"
    assert process('"abc\\"') == "ERR 1"

    # Operators longest match
    assert process("a==b") == "ID:a OP:== ID:b"
    assert process("a!=b") == "ID:a OP:!= ID:b"
    assert process("a<=b") == "ID:a OP:<= ID:b"
    assert process("a>=b") == "ID:a OP:>= ID:b"
    assert process("a&&b") == "ID:a OP:&& ID:b"
    assert process("a||b") == "ID:a OP:|| ID:b"
    assert process("a=b") == "ID:a OP:= ID:b"
    assert process("a!b") == "ID:a OP:! ID:b"
    assert process("a<b") == "ID:a OP:< ID:b"
    assert process("+-*/(){};") == "OP:+ OP:- OP:* OP:/ OP:( OP:) OP:{ OP:} OP:;"

    # Unknown character error at its column
    assert process("a @ b") == "ERR 3"
    assert process("@") == "ERR 1"
    assert process("  #") == "ERR 3"

    # Full example
    inp = 'x = 12 + y;\nif (a <= b) { s = "hi\\n"; }\nz = 3k'
    exp = ('ID:x OP:= INT:12 OP:+ ID:y OP:;\n'
           'ID:if OP:( ID:a OP:<= ID:b OP:) OP:{ ID:s OP:= STR:"hi\\n" OP:; OP:}\n'
           'ERR 5')
    assert process(inp) == exp


if __name__ == "__main__":
    data = sys.stdin.read()
    result = process(data)
    if result:
        sys.stdout.write(result + "\n")
