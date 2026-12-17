import sys
from collections import defaultdict


def parse_csv(text):
    """Parse CSV text into a list of records (each a list of field strings).
    Raises ValueError on invalid CSV."""
    records = []
    i = 0
    n = len(text)
    # We parse record by record.
    while i < n:
        # Detect an empty line (single empty field) -> skip
        # A record ends at \n (or EOF). But quoted fields may contain \n.
        fields = []
        # parse one record starting at i
        # First check: is this an empty line?
        if i < n and text[i] == '\n':
            # empty line -> skip
            i += 1
            continue
        if i >= n:
            break
        # parse fields
        while True:
            # parse one field starting at i
            if i < n and text[i] == '"':
                # quoted field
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
                            # closing quote
                            i += 1
                            closed = True
                            break
                    else:
                        buf.append(c)
                        i += 1
                if not closed:
                    raise ValueError("unclosed quote")
                # after closing quote must be , \n or EOF
                if i < n and text[i] not in (',', '\n'):
                    raise ValueError("invalid after quote")
                fields.append(''.join(buf))
            else:
                # unquoted field
                start = i
                while i < n and text[i] not in (',', '\n'):
                    if text[i] == '"':
                        raise ValueError("quote in unquoted field")
                    i += 1
                fields.append(text[start:i])
            # now at , \n or EOF
            if i < n and text[i] == ',':
                i += 1
                continue
            else:
                # end of record
                break
        # end of record: consume newline if present
        if i < n and text[i] == '\n':
            i += 1
        records.append(fields)
    return records


def process(text):
    # First line: G V
    # The first line is separated from the rest. But the first line itself
    # is not CSV; it's "G V".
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
    g_name, v_name = parts
    if g_name == '' or v_name == '':
        return "ERR"
    # parse rest as CSV
    try:
        records = parse_csv(rest)
    except ValueError:
        return "ERR"
    if not records:
        return "ERR"  # no header
    header = records[0]
    # header names distinct
    if len(set(header)) != len(header):
        return "ERR"
    if g_name not in header or v_name not in header:
        return "ERR"
    gi = header.index(g_name)
    vi = header.index(v_name)
    sums = defaultdict(int)
    count_data = 0
    for rec in records[1:]:
        if len(rec) != len(header):
            return "ERR"
        v = rec[vi]
        # validate integer: optional -, then digits (at least one)
        if v == '':
            return "ERR"
        s = v
        if s[0] == '-':
            s = s[1:]
        if s == '' or not s.isdigit():
            return "ERR"
        # isdigit accepts some unicode digits; restrict to ASCII
        for ch in s:
            if ch < '0' or ch > '9':
                return "ERR"
        val = int(v)
        sums[rec[gi]] += val
        count_data += 1
    if count_data == 0:
        return ""
    # sort by group value in ascending byte order
    keys = sorted(sums.keys(), key=lambda x: x.encode('utf-8'))
    out_lines = []
    for k in keys:
        out_lines.append(k + '\t' + str(sums[k]))
    return '\n'.join(out_lines) + '\n'


def selftest():
    # Basic example
    inp = 'city amount\ncity,amount\nParis,3\n"Rome, IT",4\nParis,-1\n'
    assert process(inp) == 'Paris\t2\nRome, IT\t4\n'
    # Empty line skipped
    inp = 'g v\ng,v\na,1\n\nb,2\n'
    assert process(inp) == 'a\t1\nb\t2\n'
    # No data records
    inp = 'g v\ng,v\n'
    assert process(inp) == ''
    # Header distinct
    inp = 'g v\ng,g\na,1\n'
    assert process(inp) == 'ERR'
    # Header missing G
    inp = 'g v\nx,v\na,1\n'
    assert process(inp) == 'ERR'
    # Wrong field count
    inp = 'g v\ng,v\na,1,2\n'
    assert process(inp) == 'ERR'
    # Invalid integer
    inp = 'g v\ng,v\na,1.5\n'
    assert process(inp) == 'ERR'
    # Invalid integer empty
    inp = 'g v\ng,v\na,\n'
    assert process(inp) == 'ERR'
    # Negative integer
    inp = 'g v\ng,v\na,-5\n'
    assert process(inp) == 'a\t-5\n'
    # Quoted field with comma and newline
    inp = 'g v\ng,v\n"a,b",1\n"c\nd",2\n'
    assert process(inp) == '"a,b"\t1\n"c\nd"\t2\n' or process(inp) == 'a,b\t1\nc\nd\t2\n'
    # The above: group values are 'a,b' and 'c\nd', output raw
    res = process(inp)
    assert res == 'a,b\t1\nc\nd\t2\n'
    # Quote inside unquoted field
    inp = 'g v\ng,v\na"b,1\n'
    assert process(inp) == 'ERR'
    # Unclosed quote
    inp = 'g v\ng,v\n"ab,1\n'
    assert process(inp) == 'ERR'
    # Doubled quotes
    inp = 'g v\ng,v\n"a""b",3\n'
    assert process(inp) == 'a"b\t3\n'
    # Quote followed by invalid char
    inp = 'g v\ng,v\n"ab"x,1\n'
    assert process(inp) == 'ERR'
    # Last record no newline
    inp = 'g v\ng,v\na,1'
    assert process(inp) == 'a\t1\n'
    # Sorting byte order
    inp = 'g v\ng,v\nb,1\nA,2\na,3\n'
    assert process(inp) == 'A\t2\na\t3\nb\t1\n'
    # Sum grouping
    inp = 'g v\ng,v\nx,1\nx,2\ny,3\n'
    assert process(inp) == 'x\t3\ny\t3\n'
    # First line format
    inp = 'g  v\ng,v\na,1\n'
    assert process(inp) == 'ERR'
    # Leading plus not allowed
    inp = 'g v\ng,v\na,+1\n'
    assert process(inp) == 'ERR'
    # Empty line only
    inp = 'g v\n\n'
    assert process(inp) == 'ERR'  # no header


if __name__ == "__main__":
    data = sys.stdin.read()
    result = process(data)
    if result == "ERR":
        sys.stdout.write("ERR\n")
    elif result == "":
        pass
    else:
        sys.stdout.write(result)
