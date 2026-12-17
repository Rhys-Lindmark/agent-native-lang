import sys
from collections import defaultdict


class CsvError(Exception):
    pass


def parse_csv(text):
    """Parse CSV text into a list of records (each a list of field strings).

    Enforces the quoting rules described in the task. Raises CsvError on any
    invalid input.
    """
    records = []
    i = 0
    n = len(text)
    # We parse field by field. A record ends at '\n' (outside quotes) or EOF.
    # An empty line (single empty field) is skipped later.
    while i < n:
        record = []
        # Parse fields of one record
        while True:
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
                    raise CsvError("unclosed quote")
                # After closing quote must be comma, newline, or EOF
                if i < n and text[i] not in (',', '\n'):
                    raise CsvError("bad char after quote")
                record.append(''.join(buf))
            else:
                # Unquoted field: read until comma or newline or EOF
                start = i
                while i < n and text[i] not in (',', '\n'):
                    if text[i] == '"':
                        raise CsvError("quote in unquoted field")
                    i += 1
                record.append(text[start:i])
            # Now at comma, newline, or EOF
            if i < n and text[i] == ',':
                i += 1
                continue
            elif i < n and text[i] == '\n':
                i += 1
                break
            else:
                # EOF
                break
        records.append(record)
    return records


def is_integer(s):
    if not s:
        return False
    if s[0] == '-':
        return len(s) > 1 and s[1:].isdigit()
    return s.isdigit()


def solve(text):
    # Split first line: "G V"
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
    g_name, v_name = parts[0], parts[1]
    if not g_name or not v_name:
        return "ERR"

    try:
        records = parse_csv(rest)
    except CsvError:
        return "ERR"

    # Skip empty records (single empty field)
    records = [r for r in records if not (len(r) == 1 and r[0] == '')]

    if not records:
        return ""

    header = records[0]
    # Header names distinct
    if len(set(header)) != len(header):
        return "ERR"
    if g_name not in header or v_name not in header:
        return "ERR"

    g_idx = header.index(g_name)
    v_idx = header.index(v_name)
    ncol = len(header)

    sums = defaultdict(int)
    for rec in records[1:]:
        if len(rec) != ncol:
            return "ERR"
        v = rec[v_idx]
        if not is_integer(v):
            return "ERR"
        sums[rec[g_idx]] += int(v)

    if not sums:
        return ""

    # Sort by group value in ascending byte order
    lines = []
    for g in sorted(sums.keys(), key=lambda s: s.encode('utf-8')):
        lines.append(g + '\t' + str(sums[g]))
    return '\n'.join(lines) + '\n'


def selftest():
    # Rule: basic example
    inp = 'city amount\ncity,amount\nParis,3\n"Rome, IT",4\nParis,-1\n'
    assert solve(inp) == 'Paris\t2\nRome, IT\t4\n'

    # Rule: skip empty lines
    inp = 'g v\ng,v\n\na,1\n\nb,2\n'
    assert solve(inp) == 'a\t1\nb\t2\n'

    # Rule: last record may lack newline
    inp = 'g v\ng,v\na,5'
    assert solve(inp) == 'a\t5\n'

    # Rule: no data records -> print nothing
    assert solve('g v\ng,v\n') == ''
    assert solve('g v\ng,v') == ''

    # Rule: quoted field with newline and comma
    inp = 'g v\ng,v\n"a,b\nc",2\n'
    assert solve(inp) == '"a,b\nc"\t2\n' or solve(inp) == 'a,b\nc\t2\n'

    # Rule: doubled quotes
    inp = 'g v\ng,v\n"he said ""hi""",1\n'
    assert solve(inp) == 'he said "hi"\t1\n'

    # Rule: invalid - quote in unquoted field
    assert solve('g v\ng,v\nab"c,1\n') == 'ERR'

    # Rule: invalid - unclosed quote
    assert solve('g v\ng,v\n"abc,1\n') == 'ERR'

    # Rule: invalid - bad char after closing quote
    assert solve('g v\ng,v\n"ab"c,1\n') == 'ERR'

    # Rule: invalid - duplicate header names
    assert solve('g v\ng,g\n') == 'ERR'

    # Rule: invalid - missing G or V in header
    assert solve('g v\ng,x\n') == 'ERR'
    assert solve('g v\nx,v\n') == 'ERR'

    # Rule: invalid - wrong field count
    assert solve('g v\ng,v\na,1,2\n') == 'ERR'
    assert solve('g v\ng,v\na\n') == 'ERR'

    # Rule: invalid - V not integer
    assert solve('g v\ng,v\na,1.5\n') == 'ERR'
    assert solve('g v\ng,v\na,\n') == 'ERR'
    assert solve('g v\ng,v\na,-\n') == 'ERR'
    assert solve('g v\ng,v\na,+1\n') == 'ERR'

    # Rule: valid negative integer
    assert solve('g v\ng,v\na,-3\n') == 'a\t-3\n'

    # Rule: ordering by byte order (uppercase before lowercase)
    inp = 'g v\ng,v\nb,1\nA,2\n'
    assert solve(inp) == 'A\t2\nb\t1\n'

    # Rule: first line must be exactly "G V" (one space)
    assert solve('g  v\ng,v\na,1\n') == 'ERR'
    assert solve('g v extra\ng,v\na,1\n') == 'ERR'

    # Rule: group value can contain comma via quoting
    inp = 'g v\ng,v\n"a,b",3\n"a,b",4\n'
    assert solve(inp) == 'a,b\t7\n'

    # Rule: empty group value
    inp = 'g v\ng,v\n,5\n,3\n'
    assert solve(inp) == '\t8\n'


if __name__ == "__main__":
    data = sys.stdin.read()
    result = solve(data)
    sys.stdout.write(result)
