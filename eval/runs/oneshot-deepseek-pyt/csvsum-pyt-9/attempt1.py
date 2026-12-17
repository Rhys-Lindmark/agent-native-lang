import sys


def parse_csv(text):
    """Parse CSV text into a list of records (lists of field strings).
    Raises ValueError on invalid syntax."""
    records = []
    i = 0
    n = len(text)
    while i < n:
        record, i = parse_record(text, i, n)
        if record is not None:
            records.append(record)
    return records


def parse_record(text, i, n):
    """Parse one record starting at position i. Returns (record or None, new_i).
    A record that is a single empty field (empty line) is skipped (None)."""
    fields = []
    while True:
        field, i = parse_field(text, i, n)
        fields.append(field)
        if i >= n:
            return fields, i
        c = text[i]
        if c == ',':
            i += 1
            continue
        elif c == '\n':
            i += 1
            return fields, i
        else:
            # Should not happen: parse_field leaves us at , \n or EOF
            raise ValueError("bad separator")


def parse_field(text, i, n):
    if i < n and text[i] == '"':
        # quoted field
        i += 1
        chars = []
        while True:
            if i >= n:
                raise ValueError("unterminated quote")
            c = text[i]
            if c == '"':
                # check for escaped quote
                if i + 1 < n and text[i + 1] == '"':
                    chars.append('"')
                    i += 2
                else:
                    i += 1
                    # closing quote must be followed by , \n or EOF
                    if i < n and text[i] not in (',', '\n'):
                        raise ValueError("bad char after quote")
                    return ''.join(chars), i
            else:
                chars.append(c)
                i += 1
    else:
        # unquoted field
        chars = []
        while i < n and text[i] not in (',', '\n'):
            c = text[i]
            if c == '"':
                raise ValueError("quote in unquoted field")
            chars.append(c)
            i += 1
        return ''.join(chars), i


def is_valid_int(s):
    if not s:
        return False
    if s[0] == '-':
        if len(s) == 1:
            return False
        s = s[1:]
    return all('0' <= c <= '9' for c in s)


def solve(text):
    # first line: G V
    nl = text.find('\n')
    if nl == -1:
        header_line = text
        rest = ''
    else:
        header_line = text[:nl]
        rest = text[nl + 1:]
    parts = header_line.split(' ')
    if len(parts) != 2:
        return "ERR"
    G, V = parts

    try:
        records = parse_csv(rest)
    except ValueError:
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
    ncols = len(header)

    sums = {}
    for rec in records[1:]:
        if len(rec) != ncols:
            return "ERR"
        v = rec[vi]
        if not is_valid_int(v):
            return "ERR"
        g = rec[gi]
        sums[g] = sums.get(g, 0) + int(v)

    if not sums:
        return ""

    out_lines = []
    for g in sorted(sums.keys(), key=lambda s: s.encode('utf-8')):
        out_lines.append(g + '\t' + str(sums[g]))
    return '\n'.join(out_lines)


def selftest():
    # basic example
    text = 'city amount\ncity,amount\nParis,3\n"Rome, IT",4\nParis,-1\n'
    assert solve(text) == 'Paris\t2\nRome, IT\t4'

    # no data records
    assert solve('city amount\ncity,amount\n') == ''
    assert solve('city amount\ncity,amount') == ''

    # empty line skipped
    text = 'g v\ng,v\n\nA,1\n\nA,2\n'
    assert solve(text) == 'A\t3'

    # quoted field with newline and escaped quote
    text = 'g v\ng,v\n"a\nb",1\n"c""d",2\n'
    assert solve(text) == 'a\nb\t1\nc"d\t2'

    # invalid: quote in unquoted field
    assert solve('g v\ng,v\nA"b,1\n') == 'ERR'

    # invalid: unterminated quote
    assert solve('g v\ng,v\n"ab,1\n') == 'ERR'

    # invalid: bad char after closing quote
    assert solve('g v\ng,v\n"ab"x,1\n') == 'ERR'

    # invalid: wrong number of fields
    assert solve('g v\ng,v\nA,1,2\n') == 'ERR'
    assert solve('g v\ng,v\nA\n') == 'ERR'

    # invalid: non-integer V
    assert solve('g v\ng,v\nA,1.5\n') == 'ERR'
    assert solve('g v\ng,v\nA,\n') == 'ERR'
    assert solve('g v\ng,v\nA,-\n') == 'ERR'
    assert solve('g v\ng,v\nA,+1\n') == 'ERR'

    # valid negative
    assert solve('g v\ng,v\nA,-5\nA,3\n') == 'A\t-2'

    # duplicate header
    assert solve('g g\ng,g\nA,1\n') == 'ERR'

    # missing column
    assert solve('g v\ng,x\nA,1\n') == 'ERR'

    # bad first line
    assert solve('g\n') == 'ERR'
    assert solve('g v w\n') == 'ERR'

    # ordering by byte order
    text = 'g v\ng,v\nb,1\nA,1\nZ,1\na,1\n'
    assert solve(text) == 'A\t1\nZ\t1\na\t1\nb\t1'

    # group value with comma
    text = 'g v\ng,v\n"x,y",1\n"x,y",2\n'
    assert solve(text) == 'x,y\t3'

    # last record without newline
    assert solve('g v\ng,v\nA,1') == 'A\t1'

    # empty quoted field as group
    text = 'g v\ng,v\n"",1\n"",2\n'
    assert solve(text) == '\t3'

    # single empty line record skipped, then data
    text = 'g v\ng,v\n\nA,5\n'
    assert solve(text) == 'A\t5'

    # quoted field with comma then EOF no newline
    text = 'g v\ng,v\n"a,b",7'
    assert solve(text) == 'a,b\t7'


def main():
    data = sys.stdin.buffer.read().decode('utf-8')
    result = solve(data)
    if result != '':
        sys.stdout.write(result + '\n')


if __name__ == '__main__':
    main()
