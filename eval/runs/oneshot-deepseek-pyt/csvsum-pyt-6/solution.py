import sys
from collections import defaultdict


class CSVError(Exception):
    pass


def parse_csv(text):
    """Parse CSV text into a list of records (each a list of fields)."""
    records = []
    i = 0
    n = len(text)
    while i < n:
        if text[i] == '\n':
            i += 1
            continue
        fields = []
        while True:
            if i < n and text[i] == '"':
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
                    raise CSVError("unclosed quote")
                if i < n and text[i] not in (',', '\n'):
                    raise CSVError("invalid char after quote")
                fields.append(''.join(buf))
            else:
                buf = []
                while i < n and text[i] not in (',', '\n'):
                    if text[i] == '"':
                        raise CSVError("quote in unquoted field")
                    buf.append(text[i])
                    i += 1
                fields.append(''.join(buf))
            if i < n and text[i] == ',':
                i += 1
                continue
            elif i < n and text[i] == '\n':
                i += 1
                break
            else:
                break
        records.append(fields)
    return records


def is_valid_int(s):
    if not s:
        return False
    start = 0
    if s[0] == '-':
        start = 1
        if len(s) == 1:
            return False
    for c in s[start:]:
        if not ('0' <= c <= '9'):
            return False
    return True


def solve(text):
    lines = text.split('\n', 1)
    if len(lines) < 1 or lines[0] == '':
        return "ERR"
    first_line = lines[0]
    parts = first_line.split(' ')
    if len(parts) != 2 or parts[0] == '' or parts[1] == '':
        return "ERR"
    G, V = parts[0], parts[1]
    if G == V:
        return "ERR"
    rest = lines[1] if len(lines) > 1 else ''
    try:
        records = parse_csv(rest)
    except CSVError:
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
    groups = defaultdict(int)
    has_data = False
    for rec in records[1:]:
        if len(rec) != len(header):
            return "ERR"
        v = rec[vi]
        if not is_valid_int(v):
            return "ERR"
        groups[rec[gi]] += int(v)
        has_data = True
    if not has_data:
        return ""
    out_lines = []
    for k in sorted(groups.keys(), key=lambda s: s.encode('utf-8')):
        out_lines.append(f"{k}\t{groups[k]}")
    return "\n".join(out_lines)


def selftest():
    text = 'city amount\ncity,amount\nParis,3\n"Rome, IT",4\nParis,-1\n'
    assert solve(text) == 'Paris\t2\nRome, IT\t4'
    text = 'city amount\ncity,amount\nParis,3'
    assert solve(text) == 'Paris\t3'
    text = 'city amount\ncity,amount\n\nParis,3\n'
    assert solve(text) == 'Paris\t3'
    text = 'city amount\ncity,amount\n'
    assert solve(text) == ''
    text = 'city amount\ncity,amount'
    assert solve(text) == ''
    text = 'a a\na,a\nx,1\n'
    assert solve(text) == 'ERR'
    # missing G: G='a' not in header ['b','c']
    text = 'a b\nb,c\nx,1\n'
    assert solve(text) == 'ERR'
    # missing V: V='b' not in header ['a','c']
    text = 'a b\na,c\nx,1\n'
    assert solve(text) == 'ERR'
    text = 'a b\na,b\nx,1,2\n'
    assert solve(text) == 'ERR'
    text = 'a b\na,b\nx,1.5\n'
    assert solve(text) == 'ERR'
    text = 'a b\na,b\nx,\n'
    assert solve(text) == 'ERR'
    text = 'a b\na,b\nx,+1\n'
    assert solve(text) == 'ERR'
    text = 'a b\na,b\nx,-5\n'
    assert solve(text) == 'x\t-5'
    text = 'g v\ng,v\n"a,b",1\n'
    assert solve(text) == 'a,b\t1'
    text = 'g v\ng,v\n"a""b",1\n'
    assert solve(text) == 'a"b\t1'
    text = 'g v\ng,v\n"a\nb",2\n'
    assert solve(text) == 'a\nb\t2'
    text = 'g v\ng,v\na"b,1\n'
    assert solve(text) == 'ERR'
    text = 'g v\ng,v\n"ab,1\n'
    assert solve(text) == 'ERR'
    text = 'g v\ng,v\n"ab"c,1\n'
    assert solve(text) == 'ERR'
    text = 'g v\ng,v\nb,1\na,2\nB,3\n'
    assert solve(text) == 'B\t3\na\t2\nb\t1'
    text = 'g v\ng,v\n,1\nx,2\n'
    assert solve(text) == '\t1\nx\t2'
    text = 'g v\ng,v\n"x,y",1\n"x,y",2\n'
    assert solve(text) == 'x,y\t3'
    assert solve('a') == 'ERR'
    assert solve('a b c\n') == 'ERR'
    assert solve('') == 'ERR'


def main():
    data = sys.stdin.read()
    result = solve(data)
    if result:
        sys.stdout.write(result + '\n')


if __name__ == "__main__":
    main()
