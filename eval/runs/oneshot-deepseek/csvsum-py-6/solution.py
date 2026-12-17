import sys


def parse_csv(text):
    records = []
    fields = []
    i = 0
    n = len(text)
    field_chars = []
    in_quotes = False
    field_started = False
    record_started = False

    def end_field():
        nonlocal field_chars, field_started
        fields.append(''.join(field_chars))
        field_chars = []
        field_started = False

    def end_record():
        nonlocal fields, record_started
        end_field()
        records.append(fields)
        fields = []
        record_started = False

    while i < n:
        ch = text[i]
        if in_quotes:
            if ch == '"':
                if i + 1 < n and text[i + 1] == '"':
                    field_chars.append('"')
                    i += 2
                    continue
                else:
                    in_quotes = False
                    i += 1
                    # next char must be comma, newline, or EOF
                    if i < n and text[i] not in (',', '\n'):
                        raise ValueError("bad quote close")
                    continue
            else:
                field_chars.append(ch)
                i += 1
                continue
        else:
            if ch == '"':
                if field_started or field_chars:
                    raise ValueError("quote not at field start")
                in_quotes = True
                field_started = True
                i += 1
                continue
            elif ch == ',':
                end_field()
                record_started = True
                i += 1
                continue
            elif ch == '\n':
                end_record()
                i += 1
                continue
            else:
                field_chars.append(ch)
                field_started = True
                record_started = True
                i += 1
                continue

    if in_quotes:
        raise ValueError("unclosed quote")

    if field_started or field_chars or fields:
        end_record()
    elif record_started:
        end_record()

    return records


def main():
    data = sys.stdin.read()
    lines = data.split('\n', 1)
    if len(lines) < 1:
        print("ERR")
        return
    first_line = lines[0]
    if first_line.endswith('\r'):
        first_line = first_line[:-1]
    parts = first_line.split(' ')
    if len(parts) != 2 or not parts[0] or not parts[1]:
        print("ERR")
        return
    g_name, v_name = parts

    rest = lines[1] if len(lines) > 1 else ""

    try:
        records = parse_csv(rest)
    except ValueError:
        print("ERR")
        return

    # Skip records that are a single empty field
    filtered = []
    for rec in records:
        if len(rec) == 1 and rec[0] == '':
            continue
        filtered.append(rec)
    records = filtered

    if not records:
        return

    header = records[0]
    if len(set(header)) != len(header):
        print("ERR")
        return
    if g_name not in header or v_name not in header:
        print("ERR")
        return

    g_idx = header.index(g_name)
    v_idx = header.index(v_name)
    ncols = len(header)

    sums = {}
    for rec in records[1:]:
        if len(rec) != ncols:
            print("ERR")
            return
        v = rec[v_idx]
        if not v:
            print("ERR")
            return
        neg = False
        j = 0
        if v[0] == '-':
            neg = True
            j = 1
        if j >= len(v):
            print("ERR")
            return
        for k in range(j, len(v)):
            if not ('0' <= v[k] <= '9'):
                print("ERR")
                return
        num = int(v)
        g = rec[g_idx]
        sums[g] = sums.get(g, 0) + num

    if not sums:
        return

    out_lines = []
    for g in sorted(sums.keys(), key=lambda s: s.encode('utf-8')):
        out_lines.append(g + '\t' + str(sums[g]))
    sys.stdout.write('\n'.join(out_lines) + ('\n' if out_lines else ''))


if __name__ == '__main__':
    main()
