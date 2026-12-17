import sys


class CSVError(Exception):
    pass


def parse_csv(text):
    """Parse CSV text into a list of records (list of fields)."""
    records = []
    record = []
    field = []
    i = 0
    n = len(text)

    # State: 0 = between fields / start of field (unquoted), 1 = inside unquoted field,
    # 2 = inside quoted field, 3 = after closing quote (expecting comma/newline/EOF)
    state = 0

    while i < n:
        ch = text[i]

        if state == 0:
            # Start of a field
            if ch == '"':
                state = 2
                i += 1
            elif ch == ',':
                record.append('')
                i += 1
            elif ch == '\n':
                record.append('')
                records.append(record)
                record = []
                i += 1
            elif ch == '\r':
                # treat \r\n as newline; bare \r invalid? We'll treat \r as part of field
                # Actually spec says records end with \n. A \r before \n is part of field?
                # Keep it simple: treat \r as normal char in unquoted field.
                field.append(ch)
                state = 1
                i += 1
            else:
                field.append(ch)
                state = 1
                i += 1

        elif state == 1:
            # Inside unquoted field
            if ch == ',':
                record.append(''.join(field))
                field = []
                state = 0
                i += 1
            elif ch == '\n':
                record.append(''.join(field))
                records.append(record)
                record = []
                field = []
                state = 0
                i += 1
            elif ch == '"':
                raise CSVError("quote inside unquoted field")
            else:
                field.append(ch)
                i += 1

        elif state == 2:
            # Inside quoted field
            if ch == '"':
                if i + 1 < n and text[i + 1] == '"':
                    field.append('"')
                    i += 2
                else:
                    state = 3
                    i += 1
            else:
                field.append(ch)
                i += 1

        elif state == 3:
            # After closing quote: expect comma, newline, or EOF
            if ch == ',':
                record.append(''.join(field))
                field = []
                state = 0
                i += 1
            elif ch == '\n':
                record.append(''.join(field))
                field = []
                records.append(record)
                record = []
                state = 0
                i += 1
            else:
                raise CSVError("invalid char after closing quote")

    # End of input
    if state == 2:
        raise CSVError("unterminated quote")
    elif state == 3:
        record.append(''.join(field))
        records.append(record)
    elif state == 1:
        record.append(''.join(field))
        records.append(record)
    elif state == 0:
        # Empty input or trailing after newline: if record has pending fields (shouldn't happen)
        if record:
            # e.g. text ended with comma
            record.append('')
            records.append(record)

    # Filter out records that are a single empty field (empty lines)
    filtered = []
    for r in records:
        if len(r) == 1 and r[0] == '':
            continue
        filtered.append(r)
    return filtered


def is_int(s):
    if not s:
        return False
    i = 0
    if s[0] == '-':
        i = 1
        if i >= len(s):
            return False
    while i < len(s):
        if not ('0' <= s[i] <= '9'):
            return False
        i += 1
    return True


def process(text):
    lines = text.split('\n', 1)
    if len(lines) < 1 or lines[0] == '':
        return "ERR"
    first = lines[0]
    parts = first.split(' ')
    if len(parts) != 2 or parts[0] == '' or parts[1] == '':
        return "ERR"
    g_name, v_name = parts[0], parts[1]

    rest = lines[1] if len(lines) > 1 else ''

    try:
        records = parse_csv(rest)
    except CSVError:
        return "ERR"

    if not records:
        # No data records? But header must exist. If rest empty, no header -> ERR?
        # The header is the first record of the CSV text. If there is no header, invalid.
        return "ERR"

    header = records[0]
    if len(header) == 0:
        return "ERR"
    if len(set(header)) != len(header):
        return "ERR"
    if g_name not in header or v_name not in header:
        return "ERR"

    g_idx = header.index(g_name)
    v_idx = header.index(v_name)
    width = len(header)

    sums = {}
    for rec in records[1:]:
        if len(rec) != width:
            return "ERR"
        v = rec[v_idx]
        if not is_int(v):
            return "ERR"
        g = rec[g_idx]
        sums[g] = sums.get(g, 0) + int(v)

    if not sums:
        return ""

    out_lines = []
    for k in sorted(sums.keys(), key=lambda s: s.encode('utf-8')):
        out_lines.append(k + '\t' + str(sums[k]))
    return '\n'.join(out_lines)


def selftest():
    # Basic example
    inp = 'city amount\ncity,amount\nParis,3\n"Rome, IT",4\nParis,-1\n'
    assert process(inp) == 'Paris\t2\nRome, IT\t4'

    # Empty data records -> nothing
    inp = 'g v\ng,v\n'
    assert process(inp) == ''

    # Empty line skipped
    inp = 'g v\ng,v\n\nA,1\n'
    assert process(inp) == 'A\t1'

    # Quoted field with comma
    inp = 'g v\ng,v\n"a,b",5\n'
    assert process(inp) == 'a,b\t5'

    # Quoted field with newline
    inp = 'g v\ng,v\n"a\nb",2\n'
    assert process(inp) == 'a\nb\t2'

    # Escaped quote
    inp = 'g v\ng,v\n"a""b",7\n'
    assert process(inp) == 'a"b\t7'

    # Negative integer
    inp = 'g v\ng,v\nX,-10\nX,3\n'
    assert process(inp) == 'X\t-7'

    # Order by byte order
    inp = 'g v\ng,v\nb,1\nA,2\na,3\n'
    assert process(inp) == 'A\t2\na\t3\nb\t1'

    # Invalid: duplicate header
    assert process('g v\ng,g,v\nA,1,2\n') == 'ERR'

    # Invalid: missing column
    assert process('g v\ng,x\nA,1\n') == 'ERR'

    # Invalid: wrong field count
    assert process('g v\ng,v\nA,1,2\n') == 'ERR'

    # Invalid: non-integer value
    assert process('g v\ng,v\nA,1.5\n') == 'ERR'

    # Invalid: empty value
    assert process('g v\ng,v\nA,\n') == 'ERR'

    # Invalid: just minus
    assert process('g v\ng,v\nA,-\n') == 'ERR'

    # Invalid: quote inside unquoted field
    assert process('g v\ng,v\nA,1"2\n') == 'ERR'

    # Invalid: unterminated quote
    assert process('g v\ng,v\nA,"1\n') == 'ERR'

    # Invalid: char after closing quote
    assert process('g v\ng,v\nA,"1"x\n') == 'ERR'

    # Quoted field at end without newline
    inp = 'g v\ng,v\nA,"1"'
    assert process(inp) == 'A\t1'

    # Last record without newline
    inp = 'g v\ng,v\nA,1'
    assert process(inp) == 'A\t1'

    # Empty header name check
    assert process(' g v\n') == 'ERR'

    # Header line with extra space
    assert process('g  v\n') == 'ERR'

    # Single empty field record skipped
    inp = 'g v\ng,v\n\n\nA,1\n'
    assert process(inp) == 'A\t1'

    # Quoted empty group
    inp = 'g v\ng,v\n"",1\n"",2\n'
    assert process(inp) == '\t3'

    # Value with plus sign is invalid
    assert process('g v\ng,v\nA,+1\n') == 'ERR'

    # Leading zeros ok
    assert process('g v\ng,v\nA,007\n') == 'A\t7'


def main():
    data = sys.stdin.read()
    result = process(data)
    if result:
        sys.stdout.write(result + '\n')


if __name__ == "__main__":
    main()
