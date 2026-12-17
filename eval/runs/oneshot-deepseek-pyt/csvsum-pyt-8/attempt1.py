import sys
import csv
import io


def parse_csv(text):
    """Parse CSV text into a list of records (lists of fields).
    Returns None if invalid."""
    records = []
    i = 0
    n = len(text)
    while i < n:
        # Check for empty line (single empty field)
        if text[i] == '\n':
            i += 1
            continue
        # Parse a record
        fields = []
        while True:
            # Parse one field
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
                            # closing quote
                            i += 1
                            closed = True
                            break
                    else:
                        buf.append(c)
                        i += 1
                if not closed:
                    return None
                fields.append(''.join(buf))
                # After closing quote must be comma, newline, or EOF
                if i < n and text[i] not in (',', '\n'):
                    return None
            else:
                # Unquoted field
                buf = []
                while i < n and text[i] not in (',', '\n'):
                    if text[i] == '"':
                        return None
                    buf.append(text[i])
                    i += 1
                fields.append(''.join(buf))
            # After field: comma or newline or EOF
            if i < n and text[i] == ',':
                i += 1
                continue
            elif i < n and text[i] == '\n':
                i += 1
                break
            elif i >= n:
                break
            else:
                return None
        # Skip if record is single empty field
        if len(fields) == 1 and fields[0] == '':
            continue
        records.append(fields)
    return records


def is_integer(s):
    if not s:
        return False
    j = 0
    if s[0] == '-':
        j = 1
        if j >= len(s):
            return False
    for k in range(j, len(s)):
        if not ('0' <= s[k] <= '9'):
            return False
    return True


def solve(text):
    # First line is G V
    nl = text.find('\n')
    if nl == -1:
        first_line = text
        rest = ''
    else:
        first_line = text[:nl]
        rest = text[nl + 1:]
    # Parse G V
    parts = first_line.split(' ')
    if len(parts) != 2:
        return 'ERR'
    G, V = parts
    if not G or not V:
        return 'ERR'
    records = parse_csv(rest)
    if records is None:
        return 'ERR'
    if not records:
        return 'ERR'
    header = records[0]
    if len(set(header)) != len(header):
        return 'ERR'
    if G not in header or V not in header:
        return 'ERR'
    gi = header.index(G)
    vi = header.index(V)
    groups = {}
    for rec in records[1:]:
        if len(rec) != len(header):
            return 'ERR'
        val = rec[vi]
        if not is_integer(val):
            return 'ERR'
        g = rec[gi]
        groups[g] = groups.get(g, 0) + int(val)
    if not groups:
        return ''
    lines = []
    for g in sorted(groups.keys(), key=lambda x: x.encode('utf-8', errors='surrogatepass')):
        lines.append(f"{g}\t{groups[g]}")
    return '\n'.join(lines)


def selftest():
    # Example
    inp = 'city amount\ncity,amount\nParis,3\n"Rome, IT",4\nParis,-1\n'
    assert solve(inp) == 'Paris\t2\nRome, IT\t4', solve(inp)

    # Empty input after header
    assert solve('a b\nx,y\n') == ''
    assert solve('a b\na,b') == ''

    # Empty line skipped
    assert solve('a b\na,b\n\nx,1\n') == 'x\t1'

    # Quoted with newline
    assert solve('a b\na,b\n"x\ny",5\n') == 'x\ny\t5'

    # Escaped quotes
    assert solve('a b\na,b\n"x""y",5\n') == 'x"y\t5'

    # Invalid: unclosed quote
    assert solve('a b\na,b\n"x,5\n') == 'ERR'

    # Invalid: quote in unquoted
    assert solve('a b\na,b\nx"y,5\n') == 'ERR'

    # Invalid: quote followed by garbage
    assert solve('a b\na,b\n"x"y,5\n') == 'ERR'

    # Invalid: duplicate header
    assert solve('a b\na,a\nx,1\n') == 'ERR'

    # Invalid: missing column
    assert solve('a b\na,c\nx,1\n') == 'ERR'

    # Invalid: wrong field count
    assert solve('a b\na,b\nx,1,2\n') == 'ERR'

    # Invalid: non-integer
    assert solve('a b\na,b\nx,1.5\n') == 'ERR'
    assert solve('a b\na,b\nx,+1\n') == 'ERR'
    assert solve('a b\na,b\nx,-\n') == 'ERR'
    assert solve('a b\na,b\nx,\n') == 'ERR'

    # Negative integers
    assert solve('a b\na,b\nx,-5\ny,-3\n') == 'x\t-5\ny\t-3'

    # Group ordering byte order
    assert solve('a b\na,b\nB,1\na,2\n') == 'B\t1\na\t2'

    # Invalid first line
    assert solve('a\n') == 'ERR'
    assert solve('a b c\n') == 'ERR'

    # Last record no newline
    assert solve('a b\na,b\nx,1') == 'x\t1'

    # Empty group value
    assert solve('a b\na,b\n,1\n') == '\t1'

    # Quoted group with comma
    assert solve('a b\na,b\n"x,y",1\n') == 'x,y\t1'

    # Header quoted
    assert solve('a b\n"a","b"\nx,1\n') == 'x\t1'

    # Single empty field line only
    assert solve('a b\na,b\n\n\n') == ''

    # Comma-only record is 2 empty fields, not skipped
    assert solve('a b\na,b\n,1\n') == '\t1'

    # Trailing comma gives empty field
    assert solve('a b\na,b\nx,1,\n') == 'ERR'

    # Missing header entirely (empty rest)
    assert solve('a b\n') == 'ERR'

    # Header only, no data
    assert solve('a b\na,b\n') == ''


if __name__ == '__main__':
    data = sys.stdin.read()
    # Handle possible \r\n? Task says \n. We'll treat \r as part of field or invalid.
    result = solve(data)
    if result == 'ERR':
        sys.stdout.write('ERR\n')
    elif result:
        sys.stdout.write(result + '\n')
