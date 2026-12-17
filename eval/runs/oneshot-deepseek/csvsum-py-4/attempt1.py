import sys

def parse_csv(text):
    records = []
    i = 0
    n = len(text)
    while i < n:
        fields = []
        # parse one record
        while True:
            if i < n and text[i] == '"':
                # quoted field
                i += 1
                buf = []
                closed = False
                while i < n:
                    c = text[i]
                    if c == '"':
                        if i + 1 < n and text[i+1] == '"':
                            buf.append('"')
                            i += 2
                            continue
                        else:
                            i += 1
                            closed = True
                            break
                    else:
                        buf.append(c)
                        i += 1
                if not closed:
                    return None  # unclosed quote
                # after closing quote, must be comma, newline, or EOF
                if i < n and text[i] not in (',', '\n'):
                    return None
                fields.append(''.join(buf))
            else:
                # unquoted field
                buf = []
                while i < n and text[i] not in (',', '\n'):
                    if text[i] == '"':
                        return None
                    buf.append(text[i])
                    i += 1
                fields.append(''.join(buf))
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
        records.append(fields)
    return records

def main():
    data = sys.stdin.read()
    # first line: G V
    nl = data.find('\n')
    if nl == -1:
        first_line = data
        rest = ''
    else:
        first_line = data[:nl]
        rest = data[nl+1:]
    parts = first_line.split(' ')
    if len(parts) != 2 or parts[0] == '' or parts[1] == '':
        print('ERR')
        return
    G, V = parts[0], parts[1]
    if G == V:
        print('ERR')
        return

    records = parse_csv(rest)
    if records is None:
        print('ERR')
        return

    # skip empty-line records (single empty field)
    filtered = []
    for r in records:
        if len(r) == 1 and r[0] == '':
            continue
        filtered.append(r)

    if not filtered:
        # no header -> no data records -> print nothing
        return

    header = filtered[0]
    # header names distinct
    if len(set(header)) != len(header):
        print('ERR')
        return
    if G not in header or V not in header:
        print('ERR')
        return
    gi = header.index(G)
    vi = header.index(V)
    ncol = len(header)

    sums = {}
    for r in filtered[1:]:
        if len(r) != ncol:
            print('ERR')
            return
        v = r[vi]
        # validate integer
        if v == '' or v == '-':
            print('ERR')
            return
        body = v[1:] if v[0] == '-' else v
        if body == '' or not body.isdigit():
            print('ERR')
            return
        # ensure digits only (isdigit may accept unicode digits; restrict to ASCII)
        for ch in body:
            if ch < '0' or ch > '9':
                print('ERR')
                return
        val = int(v)
        g = r[gi]
        sums[g] = sums.get(g, 0) + val

    if not sums:
        return

    out = []
    for g in sorted(sums.keys(), key=lambda s: s.encode('utf-8')):
        out.append(f"{g}\t{sums[g]}")
    sys.stdout.write('\n'.join(out) + ('\n' if out else ''))

main()
