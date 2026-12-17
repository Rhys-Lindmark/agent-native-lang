import sys


def parse_csv(text):
    """Parse CSV text into a list of records (list of list of str).
    Raises ValueError on invalid CSV."""
    records = []
    i = 0
    n = len(text)
    while i < n:
        # Check for empty line (single empty field) -> skip
        # An empty line is a record that is a single empty field.
        # We detect: if at position i we have '\n', that's an empty line.
        if text[i] == '\n':
            i += 1
            continue
        # Parse a record
        fields = []
        while True:
            # Parse one field starting at i
            if i < n and text[i] == '"':
                # Quoted field
                i += 1
                buf = []
                closed = False
                while i < n:
                    c = text[i]
                    if c == '"':
                        if i + 1 < n and text[i + 1] == '"':
                            buf.append('"')
                            i += 2
                        else:
                            i += 1
                            closed = True
                            break
                    else:
                        buf.append(c)
                        i += 1
                if not closed:
                    raise ValueError("unclosed quote")
                # After closing quote, must be comma, newline, or end
                if i < n and text[i] not in (',', '\n'):
                    raise ValueError("bad char after quote")
                fields.append(''.join(buf))
            else:
                # Unquoted field
                buf = []
                while i < n and text[i] not in (',', '\n'):
                    if text[i] == '"':
                        raise ValueError("quote in unquoted field")
                    buf.append(text[i])
                    i += 1
                fields.append(''.join(buf))
            # Now at comma, newline, or end
            if i >= n:
                break
            if text[i] == ',':
                i += 1
                continue
            else:  # newline
                i += 1
                break
        records.append(fields)
    return records


def is_valid_int(s):
    if not s:
        return False
    if s[0] == '-':
        return len(s) > 1 and s[1:].isdigit() and s[1:].isascii()
    return s.isdigit() and s.isascii()


def solve(text):
    # Split first line: G V
    nl = text.find('\n')
    if nl == -1:
        first_line = text
        rest = ''
    else:
        first_line = text[:nl]
        rest = text[nl + 1:]
    parts = first_line.split(' ')
    if len(parts) != 2:
        return "ERR"
    G, V = parts
    if not G or not V:
        return "ERR"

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

    sums = {}
    for rec in records[1:]:
        if len(rec) != len(header):
            return "ERR"
        val = rec[vi]
        if not is_valid_int(val):
            return "ERR"
        g = rec[gi]
        sums[g] = sums.get(g, 0) + int(val)

    if not sums:
        return ""

    out_lines = []
    for g in sorted(sums.keys(), key=lambda s: s.encode('utf-8')):
        out_lines.append(g + '\t' + str(sums[g]))
    return '\n'.join(out_lines)


def selftest():
    # Rule: basic example
    inp = 'city amount\ncity,amount\nParis,3\n"Rome, IT",4\nParis,-1\n'
    assert solve(inp) == 'Paris\t2\nRome, IT\t4', solve(inp)

    # Rule: no data records -> nothing
    assert solve('a b\na,b\n') == ''
    assert solve('a b\na,b') == ''

    # Rule: empty line skipped
    inp = 'a b\na,b\n\nx,1\n\ny,2\n'
    assert solve(inp) == 'x\t1\ny\t2', solve(inp)
    # empty line at start of data
    inp = 'a b\na,b\n\nx,1\n'
    assert solve(inp) == 'x\t1', solve(inp)
    # empty line with no trailing newline
    inp = 'a b\na,b\nx,1\n'
    assert solve(inp) == 'x\t1'

    # Rule: quoted field with comma and newline
    inp = 'a b\na,b\n"x,y",1\n"p\nq",2\n'
    assert solve(inp) == '"x,y"\t1\n"p\nq"\t2'.replace('"', ''), repr(solve(inp))
    # Actually check exact
    assert solve(inp) == 'p\nq\t2\nx,y\t1', repr(solve(inp))

    # Rule: "" inside quotes means one quote
    inp = 'a b\na,b\n"he""llo",5\n'
    assert solve(inp) == 'he"llo\t5', repr(solve(inp))

    # Rule: invalid - quote in unquoted field
    assert solve('a b\na,b\nx"y,1\n') == 'ERR'

    # Rule: invalid - unclosed quote
    assert solve('a b\na,b\n"xy,1\n') == 'ERR'

    # Rule: invalid - char after closing quote
    assert solve('a b\na,b\n"xy"z,1\n') == 'ERR'

    # Rule: header distinct
    assert solve('a a\na,a\nx,1\n') == 'ERR'

    # Rule: header must include G and V
    assert solve('a b\na,c\nx,1\n') == 'ERR'
    assert solve('a b\nb,c\nx,1\n') == 'ERR'

    # Rule: record field count mismatch
    assert solve('a b\na,b\nx,1,2\n') == 'ERR'
    assert solve('a b\na,b\nx\n') == 'ERR'

    # Rule: V must be integer
    assert solve('a b\na,b\nx,1.5\n') == 'ERR'
    assert solve('a b\na,b\nx,+1\n') == 'ERR'
    assert solve('a b\na,b\nx,\n') == 'ERR'
    assert solve('a b\na,b\nx, 1\n') == 'ERR'
    assert solve('a b\na,b\nx,-5\n') == 'x\t-5'
    assert solve('a b\na,b\nx,007\n') == 'x\t7'

    # Rule: ordering by byte order
    inp = 'a b\na,b\nb,1\na,2\nB,3\n'
    assert solve(inp) == 'B\t3\na\t2\nb\t1', repr(solve(inp))

    # Rule: negative sums
    inp = 'a b\na,b\nx,-3\ny,2\nx,-4\n'
    assert solve(inp) == 'x\t-7\ny\t2', repr(solve(inp))

    # Rule: last record may lack newline
    inp = 'a b\na,b\nx,1'
    assert solve(inp) == 'x\t1', repr(solve(inp))

    # Rule: quoted field at end without newline
    inp = 'a b\na,b\n"x",1'
    assert solve(inp) == 'x\t1', repr(solve(inp))

    # Rule: first line parsing invalid
    assert solve('a b c\na,b\nx,1\n') == 'ERR'
    assert solve('ab\na,b\nx,1\n') == 'ERR'

    # Rule: quoted empty field
    inp = 'a b\na,b\n"",1\n'
    assert solve(inp) == '\t1', repr(solve(inp))

    # Rule: field with only spaces
    inp = 'a b\na,b\n ,1\n'
    assert solve(inp) == ' \t1', repr(solve(inp))

    # Rule: CRLF? Not specified; treat \r as regular char
    # skip

    # Rule: duplicate group aggregation
    inp = 'a b\na,b\nx,1\nx,2\nx,3\n'
    assert solve(inp) == 'x\t6', repr(solve(inp))

    # Rule: no input at all
    assert solve('') == 'ERR'


def main():
    text = sys.stdin.read()
    result = solve(text)
    if result == "ERR":
        sys.stdout.write("ERR\n")
    elif result == "":
        pass
    else:
        sys.stdout.write(result + "\n")


if __name__ == "__main__":
    main()
