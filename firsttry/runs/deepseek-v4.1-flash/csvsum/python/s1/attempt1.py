import sys

def parse_csv(text):
    records = []
    fields = []
    field_chars = []
    in_quotes = False
    i = 0
    n = len(text)
    field_started = False
    quoted_field = False
    after_closing_quote = False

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
                    after_closing_quote = True
                    i += 1
                    continue
            else:
                field_chars.append(c)
                i += 1
                continue
        else:
            if after_closing_quote:
                if c == ',':
                    fields.append(''.join(field_chars))
                    field_chars = []
                    field_started = False
                    quoted_field = False
                    after_closing_quote = False
                    i += 1
                    continue
                elif c == '\n':
                    fields.append(''.join(field_chars))
                    records.append(fields)
                    fields = []
                    field_chars = []
                    field_started = False
                    quoted_field = False
                    after_closing_quote = False
                    i += 1
                    continue
                elif i == n - 1 and c == '\n':
                    pass
                else:
                    return None
            else:
                if c == '"':
                    if field_started:
                        return None
                    in_quotes = True
                    field_started = True
                    quoted_field = True
                    i += 1
                    continue
                elif c == ',':
                    fields.append(''.join(field_chars))
                    field_chars = []
                    field_started = False
                    i += 1
                    continue
                elif c == '\n':
                    fields.append(''.join(field_chars))
                    records.append(fields)
                    fields = []
                    field_chars = []
                    field_started = False
                    i += 1
                    continue
                else:
                    field_chars.append(c)
                    field_started = True
                    i += 1
                    continue

    if in_quotes:
        return None
    if after_closing_quote:
        fields.append(''.join(field_chars))
        records.append(fields)
    elif field_started or field_chars or fields:
        fields.append(''.join(field_chars))
        records.append(fields)

    return records

def main():
    data = sys.stdin.read()
    if not data:
        print("ERR")
        return
    lines = data.split('\n')
    first_line = lines[0] if lines else ''
    parts = first_line.split(' ')
    if len(parts) != 2:
        print("ERR")
        return
    G, V = parts
    if not G or not V:
        print("ERR")
        return

    rest = data[len(first_line):]
    if rest.startswith('\n'):
        rest = rest[1:]

    records = parse_csv(rest)
    if records is None:
        print("ERR")
        return

    filtered = []
    for rec in records:
        if len(rec) == 1 and rec[0] == '':
            continue
        filtered.append(rec)

    if not filtered:
        return

    header = filtered[0]
    if len(set(header)) != len(header):
        print("ERR")
        return
    if G not in header or V not in header:
        print("ERR")
        return
    gi = header.index(G)
    vi = header.index(V)

    data_records = filtered[1:]
    if not data_records:
        return

    sums = {}
    for rec in data_records:
        if len(rec) != len(header):
            print("ERR")
            return
        val_str = rec[vi]
        if not val_str:
            print("ERR")
            return
        if val_str[0] == '-':
            digits = val_str[1:]
            if not digits.isdigit():
                print("ERR")
                return
        else:
            if not val_str.isdigit():
                print("ERR")
                return
        try:
            val = int(val_str)
        except ValueError:
            print("ERR")
            return
        g = rec[gi]
        sums[g] = sums.get(g, 0) + val

    for g in sorted(sums.keys(), key=lambda s: s.encode('utf-8')):
        print(f"{g}\t{sums[g]}")

if __name__ == '__main__':
    main()
