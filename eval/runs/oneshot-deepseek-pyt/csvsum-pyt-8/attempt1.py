import sys


def parse_csv(text):
    """Parse CSV text into a list of records (each a list of field strings).
    Raises ValueError on invalid CSV."""
    records = []
    i = 0
    n = len(text)
    while i < n:
        # Parse one record
        fields = []
        # check for empty line (single empty field)
        if i < n and text[i] == '\n':
            i += 1
            continue
        if i >= n:
            break
        while True:
            # parse a field starting at i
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
                            i += 1
                            closed = True
                            break
                    else:
                        buf.append(c)
                        i += 1
                if not closed:
                    raise ValueError("unclosed quote")
                # after closing quote, must be comma, newline, or end
                if i < n and text[i] not in (',', '\n'):
                    raise ValueError("bad char after quote")
                fields.append(''.join(buf))
            else:
                # unquoted field
                start = i
                while i < n and text[i] not in (',', '\n'):
                    if text[i] == '"':
                        raise ValueError("quote in unquoted field")
                    i += 1
                fields.append(text[start:i])
            # now at comma, newline, or end
            if i >= n:
                break
            if text[i] == ',':
                i += 1
                # if we're at end or newline right after comma, that's an empty last field
                if i >= n:
                    fields.append('')
                    break
                if text[i] == '\n':
                    fields.append('')
                    i += 1
                    break
                continue
            elif text[i] == '\n':
                i += 1
                break
        records.append(fields)
    return records


def process(text):
    """Main processing: returns output string."""
    # First line: G V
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
    G, V = parts
    if G == V:
        return "ERR"
    try:
        records = parse_csv(rest)
    except ValueError:
        return "ERR"
    if not records:
        return "ERR"  # no header
    header = records[0]
    if len(set(header)) != len(header):
        return "ERR"
    if G not in header or V not in header:
        return "ERR"
    gi = header.index(G)
    vi = header.index(V)
    data = records[1:]
    sums = {}
    for rec in data:
        if len(rec) != len(header):
            return "ERR"
        val_str = rec[vi]
        # validate integer: optional -, then digits
        s = val_str
        if s == '':
            return "ERR"
        neg = False
        if s[0] == '-':
            neg = True
            s = s[1:]
        if s == '' or not s.isdigit():
            return "ERR"
        # isdigit accepts unicode digits; restrict to ascii
        for ch in s:
            if ch < '0' or ch > '9':
                return "ERR"
        val = int(val_str)
        gval = rec[gi]
        sums[gval] = sums.get(gval, 0) + val
    if not sums:
        return ""
    keys = sorted(sums.keys(), key=lambda x: x.encode('utf-8'))
    lines = [k + '\t' + str(sums[k]) for k in keys]
    return '\n'.join(lines) + '\n'


def selftest():
    # basic example
    inp = 'city amount\ncity,amount\nParis,3\n"Rome, IT",4\nParis,-1\n'
    assert process(inp) == 'Paris\t2\nRome, IT\t4\n'
    # no data records -> nothing
    assert process('g v\ng,v\n') == ''
    # empty lines skipped
    assert process('g v\ng,v\n\n\na,1\n') == 'a\t1\n'
    # quoted with newline
    inp = 'g v\ng,v\n"a\nb",2\n'
    assert process(inp) == 'a\nb\t2\n'
    # doubled quote
    inp = 'g v\ng,v\n"a""b",1\n'
    assert process(inp) == 'a"b\t1\n'
    # invalid: quote in unquoted
    assert process('g v\ng,v\na"b,1\n') == 'ERR'
    # invalid: unclosed quote
    assert process('g v\ng,v\n"ab,1\n') == 'ERR'
    # invalid: bad char after closing quote
    assert process('g v\ng,v\n"ab"c,1\n') == 'ERR'
    # invalid: wrong field count
    assert process('g v\ng,v\na,1,2\n') == 'ERR'
    # invalid: non-integer value
    assert process('g v\ng,v\na,1.5\n') == 'ERR'
    assert process('g v\ng,v\na,\n') == 'ERR'
    assert process('g v\ng,v\na,+\n') == 'ERR'
    # invalid: duplicate header
    assert process('g v\ng,g\n') == 'ERR'
    # invalid: missing column
    assert process('g v\ng,x\na,1\n') == 'ERR'
    # negative and zero
    assert process('g v\ng,v\na,-5\na,5\n') == 'a\t0\n'
    # sort byte order
    inp = 'g v\ng,v\nb,1\nA,2\n'
    assert process(inp) == 'A\t2\nb\t1\n'
    # invalid first line
    assert process('g\n') == 'ERR'
    assert process('g v x\n') == 'ERR'
    # empty input
    assert process('') == 'ERR'
    # last record without newline
    assert process('g v\ng,v\na,3') == 'a\t3\n'
    # quoted empty field as group
    inp = 'g v\ng,v\n"",1\n'
    assert process(inp) == '\t1\n'


if __name__ == "__main__":
    data = sys.stdin.read()
    result = process(data)
    sys.stdout.write(result)
