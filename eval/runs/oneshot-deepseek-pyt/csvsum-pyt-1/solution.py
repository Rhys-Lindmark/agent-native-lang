import sys


class CSVError(Exception):
    pass


def parse_csv(text):
    """Parse CSV text into a list of records (each a list of fields)."""
    records = []
    i = 0
    n = len(text)
    # We parse record by record.
    while i < n:
        # Skip empty lines: a record that is a single empty field.
        # We detect this by checking if we're at a newline or end.
        # But an empty line means: line consists of nothing before newline.
        # We'll parse a record and if it turns out to be [""] from an empty line, skip.
        record = []
        # If at end, stop
        if i >= n:
            break
        # Check for empty line: current char is newline
        if text[i] == '\n':
            # empty line, skip
            i += 1
            continue
        # Parse fields
        while True:
            # Parse one field starting at i
            if i < n and text[i] == '"':
                # quoted field
                i += 1
                buf = []
                closed = False
                while i < n:
                    c = text[i]
                    if c == '"':
                        if i + 1 < n and text[i+1] == '"':
                            buf.append('"')
                            i += 2
                        else:
                            # closing quote
                            i += 1
                            closed = True
                            break
                    else:
                        buf.append(c)
                        i += 1
                if not closed:
                    raise CSVError("unclosed quote")
                # after closing quote, must be comma, newline, or end
                if i < n and text[i] not in (',', '\n'):
                    raise CSVError("bad char after quote")
                record.append(''.join(buf))
            else:
                # unquoted field
                buf = []
                while i < n and text[i] not in (',', '\n'):
                    if text[i] == '"':
                        raise CSVError("quote in unquoted field")
                    buf.append(text[i])
                    i += 1
                record.append(''.join(buf))
            # Now at comma, newline, or end
            if i < n and text[i] == ',':
                i += 1
                continue
            else:
                # newline or end
                break
        # consume newline
        if i < n and text[i] == '\n':
            i += 1
        # Check if this record is a single empty field from an empty line
        # An empty line: record == [""] and it came from a line that was empty.
        # But a line like `""` also gives [""] but is not empty line.
        # We already skipped lines starting with newline. So here record is real.
        records.append(record)
    return records


def solve(text):
    # Split first line: G V
    # First line ends at first newline.
    nl = text.find('\n')
    if nl == -1:
        first = text
        rest = ''
    else:
        first = text[:nl]
        rest = text[nl+1:]
    parts = first.split(' ')
    if len(parts) != 2:
        return "ERR"
    G, V = parts
    if not G or not V:
        return "ERR"
    try:
        records = parse_csv(rest)
    except CSVError:
        return "ERR"
    if not records:
        return "ERR"  # no header
    header = records[0]
    # header names distinct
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
        val_str = rec[vi]
        # integer: optional -, then digits
        if not is_integer(val_str):
            return "ERR"
        val = int(val_str)
        g = rec[gi]
        sums[g] = sums.get(g, 0) + val
    if not sums:
        return ""
    # sort by group value in ascending byte order
    keys = sorted(sums.keys(), key=lambda s: s.encode('utf-8'))
    out_lines = []
    for k in keys:
        out_lines.append(k + "\t" + str(sums[k]))
    return "\n".join(out_lines)


def is_integer(s):
    if not s:
        return False
    if s[0] == '-':
        if len(s) == 1:
            return False
        return s[1:].isdigit() and s[1:].isascii()
    return s.isdigit() and s.isascii()


def selftest():
    # Basic example
    inp = 'city amount\ncity,amount\nParis,3\n"Rome, IT",4\nParis,-1\n'
    assert solve(inp) == 'Paris\t2\nRome, IT\t4'
    # No data records
    assert solve('a b\na,b\n') == ''
    # Empty line skipped
    assert solve('a b\na,b\n\nx,5\n') == 'x\t5'
    # Quoted with embedded newline
    assert solve('g v\ng,v\n"a\nb",1\n') == 'a\nb\t1'
    # Doubled quotes
    assert solve('g v\ng,v\n"a""b",2\n') == 'a"b\t2'
    # Invalid: missing column
    assert solve('g v\ng,x\n') == 'ERR'
    # Invalid: duplicate header
    assert solve('g g\ng,g\n') == 'ERR'
    # Invalid: bad integer
    assert solve('g v\ng,v\nx,1.5\n') == 'ERR'
    # Invalid: quote in unquoted
    assert solve('g v\ng,v\nx,1"2\n') == 'ERR'
    # Invalid: unclosed quote
    assert solve('g v\ng,v\n"x,1\n') == 'ERR'
    # Invalid: char after closing quote
    assert solve('g v\ng,v\n"x"y,1\n') == 'ERR'
    # Invalid: wrong field count
    assert solve('g v\ng,v\nx,1,2\n') == 'ERR'
    # Negative
    assert solve('g v\ng,v\nx,-5\nx,3\n') == 'x\t-2'
    # Byte order sorting
    assert solve('g v\ng,v\nb,1\na,2\n') == 'a\t2\nb\t1'
    # Empty field group
    assert solve('g v\ng,v\n,5\n') == '\t5'
    # Single line no newline at end
    assert solve('g v\ng,v\nx,7') == 'x\t7'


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
