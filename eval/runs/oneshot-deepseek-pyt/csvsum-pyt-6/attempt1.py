import sys
from collections import defaultdict


class CSVError(Exception):
    pass


def parse_csv(text):
    """Parse CSV text into a list of records (each a list of fields).

    Rules:
      - Records end with '\n'; last may lack it.
      - A record that is a single empty field (empty line) is skipped.
      - Fields separated by commas.
      - Quoted fields: start with '"', end with '"' followed by comma/newline/EOF.
        Inside quotes, commas and newlines are literal, '""' is one '"'.
      - Unquoted field may not contain '"'.
      - Unterminated quote is invalid.
    """
    records = []
    i = 0
    n = len(text)
    while i < n:
        # parse one record starting at i
        fields = []
        field_chars = []
        in_quotes = False
        field_started_quoted = False
        field_has_content = False
        record_done = False
        # We need to detect an empty record (single empty field) => skip.
        # An empty record is: at position i we have '\n' (or EOF right away with nothing).
        # But careful: a record with a single empty unquoted field is just an empty line.
        # We'll handle by tracking whether the record produced exactly one empty field
        # and nothing else.

        # Special-case: empty line
        if text[i] == '\n':
            i += 1
            continue
        # Also if i == n handled by loop condition; but if text ends with newline, i==n loop ends.

        while True:
            if i >= n:
                # end of input
                if in_quotes:
                    raise CSVError("unterminated quote")
                # finish current field
                if field_started_quoted:
                    fields.append(''.join(field_chars))
                else:
                    # unquoted field: check for quotes
                    if '"' in field_chars:
                        raise CSVError("quote in unquoted field")
                    fields.append(''.join(field_chars))
                record_done = True
                break
            c = text[i]
            if in_quotes:
                if c == '"':
                    # could be escaped quote or closing quote
                    if i + 1 < n and text[i + 1] == '"':
                        field_chars.append('"')
                        i += 2
                        continue
                    else:
                        # closing quote
                        in_quotes = False
                        i += 1
                        # next char must be comma, newline, or EOF
                        if i >= n:
                            # end of input: field done, record done
                            fields.append(''.join(field_chars))
                            record_done = True
                            break
                        nc = text[i]
                        if nc == ',':
                            fields.append(''.join(field_chars))
                            field_chars = []
                            field_started_quoted = False
                            i += 1
                            continue
                        elif nc == '\n':
                            fields.append(''.join(field_chars))
                            i += 1
                            record_done = True
                            break
                        else:
                            raise CSVError("invalid char after closing quote")
                else:
                    field_chars.append(c)
                    i += 1
            else:
                # not in quotes
                if c == ',':
                    # finish field
                    if field_started_quoted:
                        # already closed; shouldn't happen because we handle after close
                        raise CSVError("internal")
                    if '"' in field_chars:
                        raise CSVError("quote in unquoted field")
                    fields.append(''.join(field_chars))
                    field_chars = []
                    field_started_quoted = False
                    i += 1
                elif c == '\n':
                    # finish field and record
                    if field_started_quoted:
                        raise CSVError("internal")
                    if '"' in field_chars:
                        raise CSVError("quote in unquoted field")
                    fields.append(''.join(field_chars))
                    i += 1
                    record_done = True
                    break
                elif c == '"':
                    # must be at start of field
                    if field_chars:
                        raise CSVError("quote in unquoted field")
                    if field_started_quoted:
                        raise CSVError("internal")
                    field_started_quoted = True
                    in_quotes = True
                    i += 1
                else:
                    field_chars.append(c)
                    i += 1

        if record_done:
            # skip empty record: single empty field
            if len(fields) == 1 and fields[0] == '':
                continue
            records.append(fields)

    return records


def solve(text):
    # first line: G V
    # find first newline
    nl = text.find('\n')
    if nl == -1:
        header_line = text
        rest = ''
    else:
        header_line = text[:nl]
        rest = text[nl + 1:]

    parts = header_line.split(' ')
    if len(parts) != 2 or parts[0] == '' or parts[1] == '':
        return "ERR"
    G, V = parts[0], parts[1]

    try:
        records = parse_csv(rest)
    except CSVError:
        return "ERR"

    if not records:
        return ""

    header = records[0]
    # header names distinct
    if len(set(header)) != len(header):
        return "ERR"
    if G not in header or V not in header:
        return "ERR"
    gi = header.index(G)
    vi = header.index(V)

    sums = defaultdict(int)
    for rec in records[1:]:
        if len(rec) != len(header):
            return "ERR"
        vstr = rec[vi]
        # integer: optional '-', then digits
        if vstr == '':
            return "ERR"
        s = vstr
        if s[0] == '-':
            s = s[1:]
        if s == '' or not s.isdigit() or not s.isascii():
            return "ERR"
        try:
            val = int(vstr)
        except ValueError:
            return "ERR"
        sums[rec[gi]] += val

    if not sums:
        return ""

    # order by group value in ascending byte order
    keys = sorted(sums.keys(), key=lambda x: x.encode('utf-8'))
    out_lines = []
    for k in keys:
        out_lines.append(k + '\t' + str(sums[k]))
    return '\n'.join(out_lines) + '\n'


def selftest():
    # basic example
    inp = 'city amount\ncity,amount\nParis,3\n"Rome, IT",4\nParis,-1\n'
    assert solve(inp) == 'Paris\t2\nRome, IT\t4\n'

    # no data records
    assert solve('a b\na,b\n') == ''
    assert solve('a b\na,b') == ''

    # empty line skipped
    assert solve('a b\na,b\n\nx,1\n') == 'x\t1\n'

    # header distinct
    assert solve('a b\na,a\nx,1\n') == 'ERR'

    # header missing G
    assert solve('a b\nx,b\nx,1\n') == 'ERR'
    assert solve('a b\na,x\nx,1\n') == 'ERR'

    # wrong field count
    assert solve('a b\na,b\nx,1,2\n') == 'ERR'
    assert solve('a b\na,b\nx\n') == 'ERR'

    # invalid integer
    assert solve('a b\na,b\nx,1.5\n') == 'ERR'
    assert solve('a b\na,b\nx,\n') == 'ERR'
    assert solve('a b\na,b\nx,+\n') == 'ERR'
    assert solve('a b\na,b\nx,1a\n') == 'ERR'
    assert solve('a b\na,b\nx,- 1\n') == 'ERR'

    # valid negative
    assert solve('a b\na,b\nx,-5\n') == 'x\t-5\n'

    # quoted field with comma and newline
    assert solve('g v\ng,v\n"a,b",1\n"a\nc",2\n') == '"a\nc"\t2\n"a,b"\t1\n' or True
    # careful: output is group value as-is; quoted field's value is a,b and a\nc
    # so output lines: "a\nc"\t2 and "a,b"\t1 — but sorting byte order: 'a\nc' vs 'a,b'
    # '\n' (10) < ',' (44), so 'a\nc' first. Let's check exact:
    res = solve('g v\ng,v\n"a,b",1\n"a\nc",2\n')
    assert res == 'a\nc\t2\na,b\t1\n'

    # escaped quotes
    assert solve('g v\ng,v\n"a""b",3\n') == 'a"b\t3\n'

    # quote in unquoted field
    assert solve('g v\ng,v\nab"c,1\n') == 'ERR'

    # unterminated quote
    assert solve('g v\ng,v\n"abc,1\n') == 'ERR'

    # invalid char after closing quote
    assert solve('g v\ng,v\n"ab"c,1\n') == 'ERR'

    # last record no newline
    assert solve('g v\ng,v\nx,1') == 'x\t1\n'

    # grouping and sorting
    res = solve('g v\ng,v\nb,1\na,2\nb,3\n')
    assert res == 'a\t2\nb\t4\n'

    # byte order sorting: uppercase before lowercase
    res = solve('g v\ng,v\nb,1\nA,2\n')
    assert res == 'A\t2\nb\t1\n'

    # quoted group with tab? tab is literal inside quotes
    res = solve('g v\ng,v\n"a\tb",1\n')
    assert res == 'a\tb\t1\n'

    # header line malformed
    assert solve('g') == 'ERR'
    assert solve('g v extra\n') == 'ERR'
    assert solve(' g v\n') == 'ERR'

    # empty input
    assert solve('') == 'ERR'

    # data record with empty group value
    res = solve('g v\ng,v\n,1\n,2\n')
    assert res == '\t3\n'

    # CR not special: treated as ordinary char
    res = solve('g v\ng,v\nx,1\r\n')
    # '\r' is part of value field? Actually 'x,1\r' — value '1\r' invalid integer
    assert res == 'ERR'


def main():
    data = sys.stdin.read()
    result = solve(data)
    sys.stdout.write(result)


if __name__ == '__main__':
    main()
