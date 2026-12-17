import sys


class ParseError(Exception):
    pass


def parse_csv(text):
    """Parse CSV text into a list of records (list of list of str)."""
    records = []
    fields = []
    field_chars = []
    i = 0
    n = len(text)
    in_quotes = False
    field_started = False
    field_is_quoted = False
    at_field_start = True

    def end_field():
        nonlocal field_chars, field_started, field_is_quoted, at_field_start
        fields.append("".join(field_chars))
        field_chars = []
        field_started = False
        field_is_quoted = False
        at_field_start = True

    def end_record():
        nonlocal fields
        end_field()
        if not (len(fields) == 1 and fields[0] == ""):
            records.append(fields)
        fields = []

    while i < n:
        c = text[i]
        if in_quotes:
            if c == '"':
                if i + 1 < n and text[i + 1] == '"':
                    field_chars.append('"')
                    i += 2
                    continue
                else:
                    in_quotes = False
                    i += 1
                    if i < n:
                        nc = text[i]
                        if nc == ',':
                            end_field()
                            i += 1
                            continue
                        elif nc == '\n':
                            end_record()
                            i += 1
                            continue
                        else:
                            raise ParseError("Bad char after closing quote")
                    else:
                        end_record()
                        continue
            else:
                field_chars.append(c)
                i += 1
                continue
        else:
            if at_field_start and c == '"':
                in_quotes = True
                field_is_quoted = True
                field_started = True
                at_field_start = False
                i += 1
                continue
            if c == ',':
                end_field()
                i += 1
                continue
            if c == '\n':
                end_record()
                i += 1
                continue
            if c == '"':
                raise ParseError("Quote in unquoted field")
            field_chars.append(c)
            field_started = True
            at_field_start = False
            i += 1

    if in_quotes:
        raise ParseError("Unclosed quote")
    if field_chars or fields or field_started or field_is_quoted:
        end_record()

    return records


def is_int(s):
    if not s:
        return False
    i = 0
    if s[0] == '-':
        i = 1
        if i >= len(s):
            return False
    while i < len(s):
        if not ('0' <= s[i] <= '9'):
            return False
        i += 1
    return True


def solve(text):
    nl = text.find('\n')
    if nl == -1:
        first_line = text
        rest = ""
    else:
        first_line = text[:nl]
        rest = text[nl + 1:]

    parts = first_line.split(' ')
    if len(parts) != 2 or parts[0] == '' or parts[1] == '':
        return "ERR"
    g_name, v_name = parts[0], parts[1]

    try:
        records = parse_csv(rest)
    except ParseError:
        return "ERR"

    if not records:
        return "ERR"

    header = records[0]
    if len(set(header)) != len(header):
        return "ERR"
    if g_name not in header or v_name not in header:
        return "ERR"

    g_idx = header.index(g_name)
    v_idx = header.index(v_name)
    ncols = len(header)

    groups = {}
    for rec in records[1:]:
        if len(rec) != ncols:
            return "ERR"
        v = rec[v_idx]
        if not is_int(v):
            return "ERR"
        g = rec[g_idx]
        groups[g] = groups.get(g, 0) + int(v)

    if not groups:
        return ""

    keys = sorted(groups.keys(), key=lambda s: s.encode('utf-8'))
    lines = []
    for k in keys:
        lines.append(k + '\t' + str(groups[k]))
    return '\n'.join(lines)


def selftest():
    inp = 'city amount\ncity,amount\nParis,3\n"Rome, IT",4\nParis,-1\n'
    assert solve(inp) == 'Paris\t2\nRome, IT\t4'

    assert solve('a b\na,b\n') == ''
    assert solve('a b\na,c\n') == 'ERR'
    assert solve('a b\na,a\n') == 'ERR'
    assert solve('a b\na,b\nx,1.5\n') == 'ERR'
    assert solve('a b\na,b\nx\n') == 'ERR'
    assert solve('a b\na,b\nx"y,1\n') == 'ERR'
    assert solve('a b\na,b\n"x,1\n') == 'ERR'
    assert solve('a b\na,b\n"x""y",2\n') == 'x"y\t2'
    assert solve('a b\na,b\n\nx,1\n\n') == 'x\t1'
    assert solve('a b\na,b\nx,-5\nx,-3\n') == 'x\t-8'
    assert solve('a b\na,b\nb,1\na,2\n') == 'a\t2\nb\t1'
    assert solve('a b\na,b\n"x"y,1\n') == 'ERR'
    assert solve('a b\na,b\n,1\n') == '\t1'
    assert solve('a\n') == 'ERR'
    # quoted newline is valid
    assert solve('a b\na,b\n"x\ny",1\n') == 'x\ny\t1'


if __name__ == "__main__":
    data = sys.stdin.read()
    result = solve(data)
    if result == "ERR":
        sys.stdout.write("ERR\n")
    elif result == "":
        pass
    else:
        sys.stdout.write(result + "\n")
