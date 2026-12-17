import sys

def parse_csv(text):
    records = []
    fields = []
    field_chars = []
    i = 0
    n = len(text)
    in_quotes = False
    field_started = False
    quoted_field = False
    field_has_quote = False

    # We'll parse char by char, building fields and records.
    # State machine approach.
    current_field = []
    current_record = []
    i = 0
    n = len(text)

    while i < n:
        c = text[i]
        if in_quotes:
            if c == '"':
                if i + 1 < n and text[i+1] == '"':
                    current_field.append('"')
                    i += 2
                    continue
                else:
                    # closing quote
                    in_quotes = False
                    i += 1
                    # after closing quote, must be comma, newline, or end
                    if i < n:
                        nc = text[i]
                        if nc not in (',', '\n'):
                            return None
                    continue
            else:
                current_field.append(c)
                i += 1
                continue
        else:
            if c == '"':
                # must be at start of field
                if current_field:
                    return None
                quoted_field = True
                in_quotes = True
                i += 1
                continue
            elif c == ',':
                current_record.append(''.join(current_field))
                current_field = []
                quoted_field = False
                i += 1
                continue
            elif c == '\n':
                current_record.append(''.join(current_field))
                current_field = []
                # skip empty record (single empty field)
                if not (len(current_record) == 1 and current_record[0] == ''):
                    records.append(current_record)
                current_record = []
                quoted_field = False
                i += 1
                continue
            else:
                current_field.append(c)
                i += 1
                continue

    # end of input
    if in_quotes:
        return None
    # last field/record
    current_record.append(''.join(current_field))
    if not (len(current_record) == 1 and current_record[0] == ''):
        records.append(current_record)

    return records


def main():
    data = sys.stdin.read()
    lines = data.split('\n', 1)
    if len(lines) < 2:
        # no header line? Actually first line must be G V
        # If no newline, only first line exists -> no CSV
        header_line = lines[0]
        csv_text = ''
    else:
        header_line = lines[0]
        csv_text = lines[1]

    parts = header_line.split(' ')
    if len(parts) != 2:
        print("ERR")
        return
    G, V = parts
    if not G or not V:
        print("ERR")
        return

    records = parse_csv(csv_text)
    if records is None:
        print("ERR")
        return

    if not records:
        # no header record
        print("ERR")
        return

    header = records[0]
    if len(set(header)) != len(header):
        print("ERR")
        return
    if G not in header or V not in header:
        print("ERR")
        return

    g_idx = header.index(G)
    v_idx = header.index(V)

    sums = {}
    for rec in records[1:]:
        if len(rec) != len(header):
            print("ERR")
            return
        gval = rec[g_idx]
        vstr = rec[v_idx]
        # validate integer
        if vstr == '' or vstr == '-':
            print("ERR")
            return
        if vstr[0] == '-':
            if not vstr[1:].isdigit():
                print("ERR")
                return
        else:
            if not vstr.isdigit():
                print("ERR")
                return
        try:
            vnum = int(vstr)
        except:
            print("ERR")
            return
        sums[gval] = sums.get(gval, 0) + vnum

    if not sums:
        return

    # sort by group value in ascending byte order
    # Python string comparison is by Unicode code point, which for ASCII is same as byte order.
    # But to be safe with non-ASCII, encode to bytes.
    items = sorted(sums.items(), key=lambda kv: kv[0].encode('utf-8'))
    out_lines = []
    for gval, total in items:
        out_lines.append(f"{gval}\t{total}")
    sys.stdout.write('\n'.join(out_lines))
    if out_lines:
        sys.stdout.write('\n')


if __name__ == '__main__':
    main()
