import sys


class ParseError(Exception):
    pass


def parse_csv(text):
    """Parse CSV text into a list of records (lists of field strings)."""
    records = []
    fields = []
    field_chars = []
    i = 0
    n = len(text)
    field_started = False  # whether current field has any content/started
    in_quotes = False

    def end_field():
        fields.append(''.join(field_chars))
        field_chars.clear()

    while i < n:
        c = text[i]
        if in_quotes:
            if c == '"':
                if i + 1 < n and text[i + 1] == '"':
                    field_chars.append('"')
                    i += 2
                    continue
                else:
                    in_quotes = False
                    i += 1
                    # closing quote must be followed by , \n or EOF
                    if i < n and text[i] not in ',\n':
                        raise ParseError()
                    continue
            else:
                field_chars.append(c)
                i += 1
                continue
        else:
            if c == '"':
                # quote must start at beginning of field
                if field_chars:
                    raise ParseError()
                in_quotes = True
                field_started = True
                i += 1
                continue
            elif c == ',':
                end_field()
                field_started = False
                i += 1
                continue
            elif c == '\n':
                end_field()
                # skip a record that is a single empty field (empty line)
                if not (len(fields) == 1 and fields[0] == ''):
                    records.append(fields)
                fields = []
                field_started = False
                i += 1
                continue
            else:
                field_chars.append(c)
                field_started = True
                i += 1
                continue

    if in_quotes:
        raise ParseError()

    # end of input: finalize last field/record (if any content or fields)
    if field_chars or field_started or fields:
        end_field()
        if not (len(fields) == 1 and fields[0] == ''):
            records.append(fields)

    return records


def is_int(s):
    if not s:
        return False
    if s[0] == '-':
        s = s[1:]
        if not s:
            return False
    return s.isdigit() and s.isascii()


def solve(text):
    # split first line
    nl = text.find('\n')
    if nl == -1:
        first_line = text
        rest = ''
    else:
        first_line = text[:nl]
        rest = text[nl + 1:]

    parts = first_line.split(' ')
    if len(parts) != 2:
        return 'ERR'
    G, V = parts
    if not G or not V:
        return 'ERR'

    try:
        records = parse_csv(rest)
    except ParseError:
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

    sums = {}
    for rec in records[1:]:
        if len(rec) != len(header):
            return 'ERR'
        val = rec[vi]
        if not is_int(val):
            return 'ERR'
        g = rec[gi]
        sums[g] = sums.get(g, 0) + int(val)

    if not sums:
        return ''

    out_lines = []
    for k in sorted(sums.keys(), key=lambda s: s.encode('utf-8', errors='surrogatepass')):
        out_lines.append(k + '\t' + str(sums[k]))
    return '\n'.join(out_lines)


def selftest():
    # basic example
    inp = 'city amount\ncity,amount\nParis,3\n"Rome, IT",4\nParis,-1\n'
    assert solve(inp) == 'Paris\t2\nRome, IT\t4'

    # empty data
    assert solve('g v\ng,v\n') == ''

    # empty line skipped
    assert solve('g v\ng,v\n\nA,1\n') == 'A\t1'

    # last record no newline
    assert solve('g v\ng,v\nA,1') == 'A\t1'

    # quoted field with newline
    assert solve('g v\ng,v\n"a\nb",2\n') == 'a\nb\t2'

    # doubled quote
    assert solve('g v\ng,v\n"a""b",2\n') == 'a"b\t2'

    # invalid: quote in unquoted field
    assert solve('g v\ng,v\na"b,1\n') == 'ERR'

    # invalid: unclosed quote
    assert solve('g v\ng,v\n"ab,1\n') == 'ERR'

    # invalid: quote followed by bad char
    assert solve('g v\ng,v\n"ab"x,1\n') == 'ERR'

    # invalid: wrong field count
    assert solve('g v\ng,v\nA,1,2\n') == 'ERR'

    # invalid: non-integer V
    assert solve('g v\ng,v\nA,1.5\n') == 'ERR'

    # invalid: empty V
    assert solve('g v\ng,v\nA,\n') == 'ERR'

    # invalid: duplicate header
    assert solve('g v\ng,g,v\nA,1,2\n') == 'ERR'

    # invalid: missing V in header
    assert solve('g v\ng,x\nA,1\n') == 'ERR'

    # invalid: missing G in header
    assert solve('g v\nx,v\nA,1\n') == 'ERR'

    # invalid first line
    assert solve('g v extra\ng,v\nA,1\n') == 'ERR'

    # negative numbers
    assert solve('g v\ng,v\nA,-5\nB,-3\nA,2\n') == 'A\t-3\nB\t-3'

    # byte order sorting
    assert solve('g v\ng,v\nb,1\nA,2\na,3\n') == 'A\t2\na\t3\nb\t1'

    # quoted group with comma
    assert solve('g v\ng,v\n"x,y",1\n') == 'x,y\t1'

    # empty group value allowed
    assert solve('g v\ng,v\n,5\n') == '\t5'

    # leading zero integer ok
    assert solve('g v\ng,v\nA,007\n') == 'A\t7'

    # plus sign not allowed
    assert solve('g v\ng,v\nA,+1\n') == 'ERR'

    # lone minus not allowed
    assert solve('g v\ng,v\nA,-\n') == 'ERR'

    # whitespace not allowed in integer
    assert solve('g v\ng,v\nA, 1\n') == 'ERR'

    # empty input
    assert solve('') == 'ERR'

    # single empty field line as first record -> header empty? it's skipped as record
    # Actually empty line at start is skipped; then no header -> ERR
    assert solve('\ng v\ng,v\nA,1\n') == 'ERR'

    # quoted empty field
    assert solve('g v\ng,v\n"",1\n') == '\t1'

    # field with spaces preserved
    assert solve('g v\ng,v\n A ,1\n') == ' A \t1'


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
