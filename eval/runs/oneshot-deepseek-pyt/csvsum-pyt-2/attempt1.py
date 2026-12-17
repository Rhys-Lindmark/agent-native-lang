import sys


class CSVError(Exception):
    pass


def parse_csv(text):
    """Parse CSV text into a list of records (each a list of fields)."""
    records = []
    i = 0
    n = len(text)

    def parse_field():
        nonlocal i
        if i < n and text[i] == '"':
            # quoted field
            i += 1
            parts = []
            while True:
                if i >= n:
                    raise CSVError("unclosed quote")
                c = text[i]
                if c == '"':
                    if i + 1 < n and text[i + 1] == '"':
                        parts.append('"')
                        i += 2
                    else:
                        i += 1
                        # closing quote; must be followed by , \n or end
                        if i < n and text[i] not in ',\n':
                            raise CSVError("bad after quote")
                        return ''.join(parts)
                else:
                    parts.append(c)
                    i += 1
        else:
            # unquoted field
            start = i
            while i < n and text[i] not in ',\n':
                if text[i] == '"':
                    raise CSVError("quote in unquoted field")
                i += 1
            return text[start:i]

    while i < n:
        # parse a record
        record = []
        if i < n and text[i] == '\n':
            # empty line -> single empty field record, skip
            records.append([''])
            i += 1
            continue
        while True:
            field = parse_field()
            record.append(field)
            if i >= n:
                break
            if text[i] == ',':
                i += 1
                continue
            elif text[i] == '\n':
                i += 1
                break
            else:
                raise CSVError("unexpected char")
        records.append(record)
    return records


def is_valid_int(s):
    if not s:
        return False
    if s[0] == '-':
        rest = s[1:]
        if not rest:
            return False
        return rest.isdigit() and all('0' <= c <= '9' for c in rest)
    return s.isdigit() and all('0' <= c <= '9' for c in s)


def solve(data):
    # data is the full input text
    # first line: G V
    nl = data.find('\n')
    if nl == -1:
        header_line = data
        rest = ''
    else:
        header_line = data[:nl]
        rest = data[nl + 1:]

    # header_line must be "G V" separated by one space
    parts = header_line.split(' ')
    if len(parts) != 2:
        return "ERR"
    g_name, v_name = parts
    if not g_name or not v_name:
        return "ERR"
    # check names don't contain weird stuff? They are just names.
    # Actually the header line format: names separated by one space.
    # Ensure no extra spaces: split by ' ' gives exactly 2 non-empty parts.
    if ' ' in g_name or ' ' in v_name:
        return "ERR"

    try:
        records = parse_csv(rest)
    except CSVError:
        return "ERR"

    # filter out records that are single empty field (empty lines)
    filtered = []
    for rec in records:
        if len(rec) == 1 and rec[0] == '':
            continue
        filtered.append(rec)

    if not filtered:
        return ""

    header = filtered[0]
    # header names distinct and include G and V
    if len(set(header)) != len(header):
        return "ERR"
    try:
        g_idx = header.index(g_name)
    except ValueError:
        return "ERR"
    try:
        v_idx = header.index(v_name)
    except ValueError:
        return "ERR"

    data_records = filtered[1:]
    if not data_records:
        return ""

    sums = {}
    for rec in data_records:
        if len(rec) != len(header):
            return "ERR"
        v = rec[v_idx]
        if not is_valid_int(v):
            return "ERR"
        val = int(v)
        g = rec[g_idx]
        sums[g] = sums.get(g, 0) + val

    # order by group value in ascending byte order
    keys = sorted(sums.keys(), key=lambda s: s.encode('utf-8', errors='surrogateescape'))
    out_lines = []
    for k in keys:
        out_lines.append(f"{k}\t{sums[k]}")
    return "\n".join(out_lines)


def selftest():
    # Basic example
    inp = 'city amount\ncity,amount\nParis,3\n"Rome, IT",4\nParis,-1\n'
    assert solve(inp) == 'Paris\t2\nRome, IT\t4'

    # No data records -> nothing
    assert solve('a b\na,b\n') == ''
    assert solve('a b\n') == ''

    # Empty line skipped
    inp = 'a b\na,b\n\n1,2\n'
    assert solve(inp) == '1\t2'

    # Quoted field with comma
    inp = 'g v\ng,v\n"x,y",5\n'
    assert solve(inp) == 'x,y\t5'

    # Quoted field with newline
    inp = 'g v\ng,v\n"a\nb",7\n'
    assert solve(inp) == 'a\nb\t7'

    # Escaped quote
    inp = 'g v\ng,v\n"he said ""hi""",3\n'
    assert solve(inp) == 'he said "hi"\t3'

    # Invalid: quote in unquoted field
    assert solve('g v\ng,v\nab"c,1\n') == 'ERR'

    # Invalid: unclosed quote
    assert solve('g v\ng,v\n"abc,1\n') == 'ERR'

    # Invalid: bad after closing quote
    assert solve('g v\ng,v\n"a"b,1\n') == 'ERR'

    # Invalid: header missing V
    assert solve('g x\ng,x\n1,2\n') == 'ERR'

    # Invalid: duplicate header names
    assert solve('g g\ng,g\n1,2\n') == 'ERR'

    # Invalid: row field count mismatch
    assert solve('g v\ng,v\n1,2,3\n') == 'ERR'

    # Invalid: V not integer
    assert solve('g v\ng,v\n1,2.5\n') == 'ERR'
    assert solve('g v\ng,v\n1,\n') == 'ERR'
    assert solve('g v\ng,v\n1,-3\n') == 'ERR'  # valid actually -> should not ERR
    # fix: -3 is valid
    assert solve('g v\ng,v\n1,-3\n') == '1\t-3'

    # Negative integer valid
    assert solve('g v\ng,v\nA,-5\nA,3\n') == 'A\t-2'

    # Ordering by byte order: uppercase before lowercase
    inp = 'g v\ng,v\nb,1\nA,2\na,3\nB,4\n'
    assert solve(inp) == 'A\t2\nB\t4\na\t3\nb\t1'

    # Multiple groups
    inp = 'g v\ng,v\nx,1\ny,2\nx,3\n'
    assert solve(inp) == 'x\t4\ny\t2'

    # Empty group value allowed
    inp = 'g v\ng,v\n,5\n,6\nz,1\n'
    assert solve(inp) == '\t11\nz\t1'

    # Last record without newline
    inp = 'g v\ng,v\nA,1\nB,2'
    assert solve(inp) == 'A\t1\nB\t2'

    # Header line with wrong spacing
    assert solve('g  v\ng,v\n1,2\n') == 'ERR'
    assert solve('g\tv\ng,v\n1,2\n') == 'ERR'

    # Quoted empty field
    inp = 'g v\ng,v\n"",1\n'
    assert solve(inp) == '\t1'

    # Quoted field followed by end of input
    inp = 'g v\ng,v\n"abc",1\n"x",2'
    assert solve(inp) == 'abc\t1\nx\t2'


def main():
    data = sys.stdin.read()
    result = solve(data)
    if result:
        sys.stdout.write(result + '\n')


if __name__ == "__main__":
    main()
