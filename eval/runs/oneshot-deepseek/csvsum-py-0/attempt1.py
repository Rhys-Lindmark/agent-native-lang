import sys

def parse_csv(text):
    records = []
    field = []
    record = []
    i = 0
    n = len(text)
    at_field_start = True
    in_quotes = False

    while i < n:
        c = text[i]
        if in_quotes:
            if c == '"':
                if i + 1 < n and text[i + 1] == '"':
                    field.append('"')
                    i += 2
                else:
                    in_quotes = False
                    i += 1
                    if i < n and text[i] not in (',', '\n'):
                        return None
            else:
                field.append(c)
                i += 1
        else:
            if at_field_start and c == '"':
                in_quotes = True
                at_field_start = False
                i += 1
            elif c == ',':
                record.append(''.join(field))
                field = []
                at_field_start = True
                i += 1
            elif c == '\n':
                record.append(''.join(field))
                field = []
                records.append(record)
                record = []
                at_field_start = True
                i += 1
            elif c == '"':
                return None
            else:
                field.append(c)
                at_field_start = False
                i += 1

    if in_quotes:
        return None

    if field or record:
        record.append(''.join(field))
        records.append(record)

    return records

def main():
    data = sys.stdin.read()
    lines = data.split('\n', 1)
    if len(lines) < 1 or lines[0] == '':
        print("ERR")
        return

    header_line = lines[0]
    rest = lines[1] if len(lines) > 1 else ''

    parts = header_line.split(' ')
    if len(parts) != 2:
        print("ERR")
        return
    G, V = parts

    records = parse_csv(rest)
    if records is None:
        print("ERR")
        return

    records = [r for r in records if not (len(r) == 1 and r[0] == '')]

    if not records:
        return

    header = records[0]
    if len(header) != len(set(header)):
        print("ERR")
        return
    if G not in header or V not in header:
        print("ERR")
        return

    gi = header.index(G)
    vi = header.index(V)
    ncols = len(header)

    sums = {}
    for rec in records[1:]:
        if len(rec) != ncols:
            print("ERR")
            return
        val = rec[vi]
        if not is_valid_int(val):
            print("ERR")
            return
        g = rec[gi]
        sums[g] = sums.get(g, 0) + int(val)

    out = []
    for g in sorted(sums.keys(), key=lambda s: s.encode()):
        out.append(f"{g}\t{sums[g]}")
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')

def is_valid_int(s):
    if not s:
        return False
    if s[0] == '-':
        if len(s) == 1:
            return False
        return s[1:].isdigit()
    return s.isdigit()

if __name__ == '__main__':
    main()
