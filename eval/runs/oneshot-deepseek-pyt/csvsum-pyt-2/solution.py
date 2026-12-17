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
                        if i < n and text[i] not in ',\n':
                            raise CSVError("bad after quote")
                        return ''.join(parts)
                else:
                    parts.append(c)
                    i += 1
        else:
            start = i
            while i < n and text[i] not in ',\n':
                if text[i] == '"':
                    raise CSVError("quote in unquoted field")
                i += 1
            return text[start:i]

    while i < n:
        if text[i] == '\n':
            records.append([''])
            i += 1
            continue
        record = []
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
        return all('0' <= c <= '9' for c in rest)
    return all('0' <= c <= '9' for c in s)


def solve(data):
    nl = data.find('\n')
    if nl == -1:
        header_line = data
        rest = ''
    else:
        header_line = data[:nl]
        rest = data[nl + 1:]

    parts = header_line.split(' ')
    if len(parts) != 2:
        return "ERR"
    g_name, v_name = parts
    if not g_name or not v_name:
        return "ERR"

    try:
        records = parse_csv(rest)
    except CSVError:
        return "ERR"

    filtered = []
    for rec in records:
        if len(rec) == 1 and rec[0] == '':
            continue
        filtered.append(rec)

    if not filtered:
        return ""

    header = filtered[0]
    if len(set(header)) != len(header):
        return "ERR"
    if g_name not in header or v_name not in header:
        return "ERR"
    g_idx = header.index(g_name)
    v_idx = header.index(v_name)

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

    keys = sorted(sums.keys(), key=lambda s: s.encode('utf-8', errors='surrogateescape'))
    out_lines = []
    for k in keys:
        out_lines.append(f"{k}\t{sums[k]}")
    return "\n".join(out_lines)


def selftest():
    inp = 'city amount\ncity,amount\nParis,3\n"Rome, IT",4\nParis,-1\n'
    assert solve(inp) == 'Paris\t2\nRome, IT\t4'

    assert solve('a b\na,b\n') == ''
    assert solve('a b\n') == ''

    inp = 'a b\na,b\n\n1,2\n'
    assert solve(inp) == '1\t2'

    inp = 'g v\ng,v\n"x,y",5\n'
    assert solve(inp) == 'x,y\t5'

    inp = 'g v\ng,v\n"a\nb",7\n'
    assert solve(inp) == 'a\nb\t7'

    inp = 'g v\ng,v\n"he said ""hi""",3\n'
    assert solve(inp) == 'he said "hi"\t3'

    assert solve('g v\ng,v\nab"c,1\n') == 'ERR'
    assert solve('g v\ng,v\n"abc,1\n') == 'ERR'
    assert solve('g v\ng,v\n"a"b,1\n') == 'ERR'

    # Header missing V (must reference V name that isn't present)
    assert solve('g v\ng,x\n1,2\n') == 'ERR'

    assert solve('g g\ng,g\n1,2\n') == 'ERR'
    assert solve('g v\ng,v\n1,2,3\n') == 'ERR'
    assert solve('g v\ng,v\n1,2.5\n') == 'ERR'
    assert solve('g v\ng,v\n1,\n') == 'ERR'
    assert solve('g v\ng,v\n1,-3\n') == '1\t-3'

    assert solve('g v\ng,v\nA,-5\nA,3\n') == 'A\t-2'

    inp = 'g v\ng,v\nb,1\nA,2\na,3\nB,4\n'
    assert solve(inp) == 'A\t2\nB\t4\na\t3\nb\t1'

    inp = 'g v\ng,v\nx,1\ny,2\nx,3\n'
    assert solve(inp) == 'x\t4\ny\t2'

    inp = 'g v\ng,v\n,5\n,6\nz,1\n'
    assert solve(inp) == '\t11\nz\t1'

    inp = 'g v\ng,v\nA,1\nB,2'
    assert solve(inp) == 'A\t1\nB\t2'

    assert solve('g  v\ng,v\n1,2\n') == 'ERR'
    assert solve('g\tv\ng,v\n1,2\n') == 'ERR'

    inp = 'g v\ng,v\n"",1\n'
    assert solve(inp) == '\t1'

    inp = 'g v\ng,v\n"abc",1\n"x",2'
    assert solve(inp) == 'abc\t1\nx\t2'


def main():
    data = sys.stdin.read()
    result = solve(data)
    if result:
        sys.stdout.write(result + '\n')


if __name__ == "__main__":
    main()
