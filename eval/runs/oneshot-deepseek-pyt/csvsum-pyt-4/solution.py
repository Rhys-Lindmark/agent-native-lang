import sys


class CSVError(Exception):
    pass


def parse_csv(text):
    """Parse CSV text into a list of records (each a list of field strings).

    Empty records (a single empty field / blank line) are skipped, except we
    need to handle them per the spec: a record that is a single empty field
    (an empty line) is skipped.
    """
    records = []
    i = 0
    n = len(text)

    # We parse record by record.
    while i < n:
        # Parse one record starting at i.
        fields = []
        # Handle empty line: if at position i we have '\n', it's an empty record.
        if text[i] == '\n':
            # Empty line -> single empty field record, skip it.
            i += 1
            continue

        # Parse fields until newline or end of input.
        while True:
            if i >= n:
                # End of input after a comma? That means an empty last field.
                # Actually if we're here it's because we just consumed a comma
                # and hit end of input -> empty field.
                fields.append('')
                break

            ch = text[i]
            if ch == '"':
                # Quoted field.
                i += 1  # skip opening quote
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
                    raise CSVError("unclosed quote")
                # After closing quote must be comma, newline, or end of input.
                if i < n and text[i] not in (',', '\n'):
                    raise CSVError("invalid char after closing quote")
                fields.append(''.join(buf))
                if i >= n:
                    break
                if text[i] == '\n':
                    i += 1
                    break
                # text[i] == ','
                i += 1
                continue
            else:
                # Unquoted field: read until comma or newline or end.
                buf = []
                while i < n and text[i] not in (',', '\n'):
                    if text[i] == '"':
                        raise CSVError("quote in unquoted field")
                    buf.append(text[i])
                    i += 1
                fields.append(''.join(buf))
                if i >= n:
                    break
                if text[i] == '\n':
                    i += 1
                    break
                # text[i] == ','
                i += 1
                continue

        # Skip empty records (single empty field).
        if len(fields) == 1 and fields[0] == '':
            continue
        records.append(fields)

    return records


def is_valid_int(s):
    if not s:
        return False
    idx = 0
    if s[0] == '-':
        idx = 1
        if idx >= len(s):
            return False
    for c in s[idx:]:
        if not ('0' <= c <= '9'):
            return False
    return True


def solve(text):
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
        return 'ERR'
    G, V = parts

    try:
        records = parse_csv(rest)
    except CSVError:
        return 'ERR'

    if not records:
        return 'ERR'

    header = records[0]
    # Header names must be distinct and must include G and V.
    if len(set(header)) != len(header):
        return 'ERR'
    if G not in header or V not in header:
        return 'ERR'

    g_idx = header.index(G)
    v_idx = header.index(V)
    ncols = len(header)

    sums = {}
    for rec in records[1:]:
        if len(rec) != ncols:
            return 'ERR'
        v_str = rec[v_idx]
        if not is_valid_int(v_str):
            return 'ERR'
        val = int(v_str)
        g_val = rec[g_idx]
        sums[g_val] = sums.get(g_val, 0) + val

    if not sums:
        return ''

    # Order by group value in ascending byte order.
    keys = sorted(sums.keys(), key=lambda s: s.encode('utf-8'))
    out_lines = [f"{k}\t{sums[k]}" for k in keys]
    return '\n'.join(out_lines)


def selftest():
    # Basic example
    inp = 'city amount\ncity,amount\nParis,3\n"Rome, IT",4\nParis,-1\n'
    assert solve(inp) == 'Paris\t2\nRome, IT\t4'

    # No data records -> empty output
    assert solve('g v\ng,v\n') == ''

    # Empty line skipped
    assert solve('g v\ng,v\n\na,1\n') == 'a\t1'

    # Quoted field with newline inside
    inp = 'g v\ng,v\n"a\nb",2\n'
    assert solve(inp) == 'a\nb\t2'

    # Escaped quote
    inp = 'g v\ng,v\n"a""b",3\n'
    assert solve(inp) == 'a"b\t3'

    # Quote in unquoted field -> ERR
    assert solve('g v\ng,v\na"b,1\n') == 'ERR'

    # Unclosed quote -> ERR
    assert solve('g v\ng,v\n"abc,1\n') == 'ERR'

    # Invalid char after closing quote -> ERR
    assert solve('g v\ng,v\n"a"x,1\n') == 'ERR'

    # Wrong number of fields -> ERR
    assert solve('g v\ng,v\na,1,2\n') == 'ERR'

    # Non-integer value -> ERR
    assert solve('g v\ng,v\na,1.5\n') == 'ERR'

    # Duplicate header -> ERR
    assert solve('g v\ng,g\n') == 'ERR'

    # Missing G or V -> ERR
    assert solve('g v\ng,x\n') == 'ERR'

    # Bad first line -> ERR
    assert solve('g v x\n') == 'ERR'

    # Byte order sorting
    inp = 'g v\ng,v\nb,1\na,2\n'
    assert solve(inp) == 'a\t2\nb\t1'

    # Negative numbers and optional minus
    assert solve('g v\ng,v\na,-5\n') == 'a\t-5'
    assert solve('g v\ng,v\na,-\n') == 'ERR'
    assert solve('g v\ng,v\na,-0\n') == 'a\t0'

    # Last record without newline
    assert solve('g v\ng,v\na,1') == 'a\t1'

    # Empty field value -> ERR
    assert solve('g v\ng,v\na,\n') == 'ERR'

    # Single empty field record skipped (not header)
    assert solve('g v\ng,v\n,\n') == 'ERR'  # two empty fields is a data record with empty v

    # Header only with no newline after
    assert solve('g v\ng,v') == ''

    # Quoted empty field
    assert solve('g v\ng,v\n"",5\n') == '\t5'


def main():
    data = sys.stdin.read()
    result = solve(data)
    if result == 'ERR':
        sys.stdout.write('ERR\n')
    elif result == '':
        pass
    else:
        sys.stdout.write(result + '\n')


if __name__ == '__main__':
    main()
