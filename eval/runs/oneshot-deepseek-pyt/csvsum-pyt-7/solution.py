import sys


class CSVError(Exception):
    pass


def parse_csv(text):
    """Parse CSV text into a list of records (lists of fields)."""
    records = []
    i = 0
    n = len(text)
    while i < n:
        # Parse one record
        fields = []
        # Handle empty line (single empty field)
        if i < n and text[i] == '\n':
            i += 1
            continue
        while True:
            # Parse one field
            if i < n and text[i] == '"':
                # Quoted field
                i += 1
                buf = []
                while True:
                    if i >= n:
                        raise CSVError("unclosed quote")
                    c = text[i]
                    if c == '"':
                        if i + 1 < n and text[i + 1] == '"':
                            buf.append('"')
                            i += 2
                        else:
                            i += 1
                            break
                    else:
                        buf.append(c)
                        i += 1
                fields.append(''.join(buf))
                # After closing quote: must be comma, newline, or end
                if i >= n:
                    break
                c = text[i]
                if c == ',':
                    i += 1
                    continue
                elif c == '\n':
                    i += 1
                    break
                else:
                    raise CSVError("bad char after quote")
            else:
                # Unquoted field
                buf = []
                while i < n:
                    c = text[i]
                    if c == ',':
                        break
                    if c == '\n':
                        break
                    if c == '"':
                        raise CSVError("quote in unquoted field")
                    buf.append(c)
                    i += 1
                fields.append(''.join(buf))
                if i >= n:
                    break
                c = text[i]
                if c == ',':
                    i += 1
                    continue
                elif c == '\n':
                    i += 1
                    break
        records.append(fields)
    return records


def is_int(s):
    if not s:
        return False
    if s[0] == '-':
        rest = s[1:]
        if not rest:
            return False
        return rest.isdigit() and rest.isascii()
    return s.isdigit() and s.isascii()


def solve(text):
    # First line: G V
    nl = text.find('\n')
    if nl == -1:
        first = text
        rest = ''
    else:
        first = text[:nl]
        rest = text[nl + 1:]
    parts = first.split(' ')
    if len(parts) != 2:
        return "ERR\n"
    G, V = parts
    if not G or not V:
        return "ERR\n"
    try:
        records = parse_csv(rest)
    except CSVError:
        return "ERR\n"
    if not records:
        return "ERR\n"
    header = records[0]
    if len(set(header)) != len(header):
        return "ERR\n"
    if G not in header or V not in header:
        return "ERR\n"
    gi = header.index(G)
    vi = header.index(V)
    sums = {}
    for rec in records[1:]:
        if len(rec) != len(header):
            return "ERR\n"
        val = rec[vi]
        if not is_int(val):
            return "ERR\n"
        g = rec[gi]
        sums[g] = sums.get(g, 0) + int(val)
    if not sums:
        return ""
    out = []
    for k in sorted(sums.keys(), key=lambda s: s.encode('utf-8', 'surrogatepass')):
        out.append(k + '\t' + str(sums[k]))
    return '\n'.join(out) + '\n'


def selftest():
    # Basic example
    inp = 'city amount\ncity,amount\nParis,3\n"Rome, IT",4\nParis,-1\n'
    assert solve(inp) == 'Paris\t2\nRome, IT\t4\n'
    # No data records
    assert solve('city amount\ncity,amount\n') == ''
    # Empty input line skipped
    assert solve('a b\na,b\n\nx,1\n') == 'x\t1\n'
    # Quoted newline
    assert solve('g v\ng,v\n"a\nb",5\n') == 'a\nb\t5\n'
    # Escaped quote
    assert solve('g v\ng,v\n"a""b",2\n') == 'a"b\t2\n'
    # Negative
    assert solve('g v\ng,v\nx,-5\n') == 'x\t-5\n'
    # Invalid: quote in unquoted
    assert solve('g v\ng,v\na"b,1\n') == 'ERR\n'
    # Invalid: unclosed quote
    assert solve('g v\ng,v\n"ab,1\n') == 'ERR\n'
    # Invalid: bad char after closing quote
    assert solve('g v\ng,v\n"ab"x,1\n') == 'ERR\n'
    # Invalid: wrong field count
    assert solve('g v\ng,v\na,1,2\n') == 'ERR\n'
    # Invalid: non-integer V
    assert solve('g v\ng,v\na,1.5\n') == 'ERR\n'
    # Invalid: missing header column
    assert solve('g v\ng,x\na,1\n') == 'ERR\n'
    # Invalid: duplicate header
    assert solve('g v\ng,g\na,1\n') == 'ERR\n'
    # Invalid: no header at all
    assert solve('g v\n') == 'ERR\n'
    # Invalid first line
    assert solve('g v w\n') == 'ERR\n'
    # Sort order byte order
    assert solve('g v\ng,v\nb,1\na,2\n') == 'a\t2\nb\t1\n'
    # Quoted field with comma in header
    assert solve('g v\ng,v\n"a,b",3\n') == 'a,b\t3\n'
    # Last record without newline
    assert solve('g v\ng,v\na,7') == 'a\t7\n'
    # Empty group value
    assert solve('g v\ng,v\n,4\n') == '\t4\n'
    # Quoted empty field
    assert solve('g v\ng,v\n"",4\n') == '\t4\n'
    # Plus sign not allowed
    assert solve('g v\ng,v\na,+1\n') == 'ERR\n'
    # Quoted field closing at end without newline
    assert solve('g v\ng,v\n"a",1') == 'a\t1\n'


if __name__ == "__main__":
    data = sys.stdin.read()
    sys.stdout.write(solve(data))
