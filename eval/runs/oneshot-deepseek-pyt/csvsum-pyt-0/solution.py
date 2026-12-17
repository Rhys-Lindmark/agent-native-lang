import sys
from typing import Dict, List, Tuple


def parse_csv(text: str) -> List[List[str]]:
    records: List[List[str]] = []
    fields: List[str] = []
    i = 0
    n = len(text)
    field_chars: List[str] = []
    in_quotes = False
    field_started = False
    at_field_start = True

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
                    if i < n and text[i] not in (',', '\n'):
                        return None
                    continue
            else:
                field_chars.append(c)
                i += 1
                continue
        else:
            if c == ',':
                fields.append(''.join(field_chars))
                field_chars = []
                at_field_start = True
                i += 1
                continue
            elif c == '\n':
                fields.append(''.join(field_chars))
                field_chars = []
                records.append(fields)
                fields = []
                at_field_start = True
                i += 1
                continue
            elif c == '"':
                if not at_field_start:
                    return None
                in_quotes = True
                at_field_start = False
                i += 1
                continue
            else:
                field_chars.append(c)
                at_field_start = False
                i += 1
                continue

    if in_quotes:
        return None

    if field_chars or fields:
        fields.append(''.join(field_chars))
        records.append(fields)
    elif n > 0 and text[-1] == ',':
        fields.append('')
        records.append(fields)

    if n == 0:
        return []

    return records


def is_valid_int(s: str) -> bool:
    if not s:
        return False
    i = 0
    if s[0] == '-':
        i = 1
        if i >= len(s):
            return False
    for j in range(i, len(s)):
        if not ('0' <= s[j] <= '9'):
            return False
    return True


def solve(text: str) -> str:
    lines = text.split('\n')
    if not lines:
        return "ERR"
    first_line = lines[0]
    header_parts = first_line.split(' ')
    if len(header_parts) != 2:
        return "ERR"
    G, V = header_parts
    if not G or not V:
        return "ERR"

    rest = '\n'.join(lines[1:]) if len(lines) > 1 else ''
    records = parse_csv(rest)
    if records is None:
        return "ERR"

    filtered: List[List[str]] = []
    for rec in records:
        if len(rec) == 1 and rec[0] == '':
            continue
        filtered.append(rec)

    if not filtered:
        return ""

    header = filtered[0]
    if len(set(header)) != len(header):
        return "ERR"
    if G not in header or V not in header:
        return "ERR"
    gi = header.index(G)
    vi = header.index(V)
    ncols = len(header)

    sums: Dict[str, int] = {}
    for rec in filtered[1:]:
        if len(rec) != ncols:
            return "ERR"
        val = rec[vi]
        if not is_valid_int(val):
            return "ERR"
        grp = rec[gi]
        sums[grp] = sums.get(grp, 0) + int(val)

    out_lines = []
    for k in sorted(sums.keys(), key=lambda s: s.encode('utf-8', errors='surrogatepass')):
        out_lines.append(f"{k}\t{sums[k]}")
    return '\n'.join(out_lines)


def selftest() -> None:
    # Basic example
    assert solve('city amount\ncity,amount\nParis,3\n"Rome, IT",4\nParis,-1\n') == 'Paris\t2\nRome, IT\t4'

    # No data records -> nothing
    assert solve('g v\ng,v\n') == ''

    # Empty line skipped
    assert solve('g v\ng,v\n\nA,1\n') == 'A\t1'

    # Quoted with embedded quote
    assert solve('g v\ng,v\n"a""b",2\n') == 'a"b\t2'

    # Quoted with newline
    assert solve('g v\ng,v\n"a\nb",5\n') == 'a\nb\t5'

    # Invalid: unclosed quote
    assert solve('g v\ng,v\n"a,1\n') == 'ERR'

    # Invalid: quote inside unquoted field
    assert solve('g v\ng,v\na"b,1\n') == 'ERR'

    # Invalid: quote not at field start
    assert solve('g v\ng,v\na,"b"c\n') == 'ERR'

    # Invalid: duplicate header
    assert solve('g v\ng,g\nA,1\n') == 'ERR'

    # Invalid: missing column in header
    assert solve('g v\nx,v\nA,1\n') == 'ERR'

    # Invalid: wrong number of fields
    assert solve('g v\ng,v\nA,1,2\n') == 'ERR'

    # Invalid: non-integer value
    assert solve('g v\ng,v\nA,x\n') == 'ERR'

    # Invalid: empty value
    assert solve('g v\ng,v\nA,\n') == 'ERR'

    # Valid: negative
    assert solve('g v\ng,v\nA,-5\n') == 'A\t-5'

    # Sorting by byte order
    assert solve('g v\ng,v\nb,1\na,2\n') == 'a\t2\nb\t1'

    # Group value with comma preserved
    assert solve('g v\ng,v\n"x,y",1\n') == 'x,y\t1'

    # Header line with quoted names? G V line is space separated, not CSV
    assert solve('g v\ng,v\nA,1\nB,2\nA,3\n') == 'A\t4\nB\t2'

    # Empty input
    assert solve('') == 'ERR'

    # Only header line, no newline
    assert solve('g v') == ''


def main() -> None:
    data = sys.stdin.read()
    result = solve(data)
    if result == "ERR":
        sys.stdout.write("ERR\n")
    elif result == "":
        pass
    else:
        sys.stdout.write(result + "\n")


if __name__ == "__main__":
    main()
