import sys


class CSVError(Exception):
    pass


def parse_csv(text):
    """Parse CSV text into a list of records (each a list of field strings)."""
    records = []
    fields = []
    field = []
    i = 0
    n = len(text)
    state = "start"  # start of field
    in_quotes = False
    field_started = False
    record_has_content = False

    while i < n:
        c = text[i]
        if in_quotes:
            if c == '"':
                if i + 1 < n and text[i + 1] == '"':
                    field.append('"')
                    i += 2
                    continue
                else:
                    in_quotes = False
                    i += 1
                    state = "after_quote"
                    continue
            else:
                field.append(c)
                i += 1
                continue
        else:
            if state == "after_quote":
                if c == ',':
                    fields.append(''.join(field))
                    field = []
                    state = "start"
                    i += 1
                    continue
                elif c == '\n':
                    fields.append(''.join(field))
                    field = []
                    records.append(fields)
                    fields = []
                    state = "start"
                    record_has_content = False
                    i += 1
                    continue
                elif c == '\r':
                    # treat \r as part of newline handling; skip if followed by \n
                    i += 1
                    continue
                else:
                    raise CSVError("invalid after closing quote")
            elif state == "start":
                if c == '"':
                    in_quotes = True
                    state = "in_quotes"
                    field_started = True
                    record_has_content = True
                    i += 1
                    continue
                elif c == ',':
                    fields.append('')
                    record_has_content = True
                    i += 1
                    continue
                elif c == '\n':
                    # end of record
                    fields.append('')
                    # check if record is single empty field
                    if len(fields) == 1 and fields[0] == '':
                        fields = []
                        state = "start"
                        record_has_content = False
                        i += 1
                        continue
                    records.append(fields)
                    fields = []
                    record_has_content = False
                    i += 1
                    continue
                elif c == '\r':
                    i += 1
                    continue
                else:
                    field.append(c)
                    state = "in_field"
                    record_has_content = True
                    i += 1
                    continue
            elif state == "in_field":
                if c == ',':
                    fields.append(''.join(field))
                    field = []
                    state = "start"
                    i += 1
                    continue
                elif c == '\n':
                    fields.append(''.join(field))
                    field = []
                    records.append(fields)
                    fields = []
                    state = "start"
                    record_has_content = False
                    i += 1
                    continue
                elif c == '\r':
                    i += 1
                    continue
                elif c == '"':
                    raise CSVError("quote in unquoted field")
                else:
                    field.append(c)
                    i += 1
                    continue
            elif state == "in_quotes":
                # shouldn't reach here
                raise CSVError("bad state")
    # end of input
    if in_quotes:
        raise CSVError("unclosed quote")
    if state == "after_quote":
        fields.append(''.join(field))
        records.append(fields)
    elif state == "in_field" or state == "start":
        if state == "in_field" or record_has_content or len(fields) > 0:
            fields.append(''.join(field))
            # skip empty single-field record
            if not (len(fields) == 1 and fields[0] == ''):
                records.append(fields)
    return records


def is_valid_int(s):
    if not s:
        return False
    if s[0] == '-':
        if len(s) == 1:
            return False
        return s[1:].isdigit() and s[1:].isascii()
    return s.isdigit() and s.isascii()


def solve(text):
    # split first line: G V
    nl = text.find('\n')
    if nl == -1:
        first_line = text
        rest = ''
    else:
        first_line = text[:nl]
        rest = text[nl + 1:]
    parts = first_line.split(' ')
    if len(parts) != 2 or parts[0] == '' or parts[1] == '':
        return "ERR"
    G, V = parts[0], parts[1]
    try:
        records = parse_csv(rest)
    except CSVError:
        return "ERR"
    if not records:
        return "ERR"
    header = records[0]
    if len(set(header)) != len(header):
        return "ERR"
    if G not in header or V not in header:
        return "ERR"
    gi = header.index(G)
    vi = header.index(V)
    sums = {}
    for rec in records[1:]:
        if len(rec) != len(header):
            return "ERR"
        v = rec[vi]
        if not is_valid_int(v):
            return "ERR"
        g = rec[gi]
        sums[g] = sums.get(g, 0) + int(v)
    if not sums:
        return ""
    lines = []
    for g in sorted(sums.keys(), key=lambda x: x.encode('utf-8')):
        lines.append(g + '\t' + str(sums[g]))
    return '\n'.join(lines)


def selftest():
    # basic example
    inp = 'city amount\ncity,amount\nParis,3\n"Rome, IT",4\nParis,-1\n'
    assert solve(inp) == 'Paris\t2\nRome, IT\t4'

    # no data records
    assert solve('a b\na,b\n') == ''
    assert solve('a b\na,b') == ''

    # empty line skipped
    assert solve('a b\na,b\n\nx,1\n') == 'x\t1'

    # quoted with newline
    inp = 'g v\ng,v\n"a\nb",5\n'
    assert solve(inp) == 'a\nb\t5'

    # escaped quote
    inp = 'g v\ng,v\n"a""b",2\n'
    assert solve(inp) == 'a"b\t2'

    # distinct headers required
    assert solve('a a\na,a\nx,1\n') == 'ERR'

    # header must include G and V
    assert solve('a b\nc,d\nx,1\n') == 'ERR'

    # wrong field count
    assert solve('g v\ng,v\nx,1,2\n') == 'ERR'

    # invalid integer
    assert solve('g v\ng,v\nx,abc\n') == 'ERR'
    assert solve('g v\ng,v\nx,1.5\n') == 'ERR'
    assert solve('g v\ng,v\nx,\n') == 'ERR'
    assert solve('g v\ng,v\nx,-\n') == 'ERR'

    # negative
    assert solve('g v\ng,v\nx,-3\ny,-4\n') == 'x\t-3\ny\t-4'

    # quote in unquoted field
    assert solve('g v\ng,v\nx"y,1\n') == 'ERR'

    # unclosed quote
    assert solve('g v\ng,v\n"xy,1\n') == 'ERR'

    # closing quote followed by junk
    assert solve('g v\ng,v\n"x"y,1\n') == 'ERR'

    # ordering by byte order
    inp = 'g v\ng,v\nb,1\nA,1\na,1\n'
    assert solve(inp) == 'A\t1\na\t1\nb\t1'

    # quoted field starting at field start
    assert solve('g v\ng,v\nx,1\n"q",2\n') == 'q\t2\nx\t1'

    # empty group value
    inp = 'g v\ng,v\n,5\n'
    assert solve(inp) == '\t5'

    # last record without newline
    assert solve('g v\ng,v\nx,1') == 'x\t1'

    # blank line at end
    assert solve('g v\ng,v\nx,1\n\n') == 'x\t1'


def main():
    data = sys.stdin.read()
    result = solve(data)
    if result == "ERR":
        sys.stdout.write("ERR\n")
    elif result == "":
        pass
    else:
        sys.stdout.write(result + "\n")


if __name__ == "__main__":
    selftest()
    main()
