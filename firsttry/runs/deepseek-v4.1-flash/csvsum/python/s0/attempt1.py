import sys


def parse_csv(text):
    records = []
    fields = []
    field_chars = []
    i = 0
    n = len(text)
    in_quotes = False
    field_started = False
    # We build records; a record is a list of fields.
    # State machine.
    cur_field = []
    cur_field_quoted = False
    cur_field_started = False
    record = []
    i = 0
    while i < n:
        c = text[i]
        if in_quotes:
            if c == '"':
                if i + 1 < n and text[i + 1] == '"':
                    cur_field.append('"')
                    i += 2
                    continue
                else:
                    # closing quote
                    in_quotes = False
                    i += 1
                    # next must be comma, newline, or end
                    if i < n and text[i] not in (',', '\n'):
                        return None
                    continue
            else:
                cur_field.append(c)
                i += 1
                continue
        else:
            if c == '"':
                if cur_field_started:
                    return None  # quote in unquoted field
                in_quotes = True
                cur_field_quoted = True
                cur_field_started = True
                i += 1
                continue
            elif c == ',':
                record.append(''.join(cur_field))
                cur_field = []
                cur_field_started = False
                cur_field_quoted = False
                i += 1
                continue
            elif c == '\n':
                record.append(''.join(cur_field))
                cur_field = []
                cur_field_started = False
                cur_field_quoted = False
                records.append(record)
                record = []
                i += 1
                continue
            else:
                cur_field.append(c)
                cur_field_started = True
                i += 1
                continue
    if in_quotes:
        return None
    # end of input
    if cur_field_started or cur_field or record:
        record.append(''.join(cur_field))
        records.append(record)
    # Note: an empty line should be skipped (single empty field)
    # A record that is a single empty field (empty line) is skipped.
    filtered = []
    for r in records:
        if len(r) == 1 and r[0] == '':
            continue
        filtered.append(r)
    return filtered


def main():
    data = sys.stdin.read()
    lines = data.split('\n', 1)
    if len(lines) < 1:
        print("ERR")
        return
    first_line = lines[0]
    if len(lines) == 1:
        rest = ''
    else:
        rest = lines[1]
    parts = first_line.split(' ')
    if len(parts) != 2:
        print("ERR")
        return
    G, V = parts
    if not G or not V:
        print("ERR")
        return

    records = parse_csv(rest)
    if records is None:
        print("ERR")
        return

    if not records:
        # no header
        print("ERR")
        return

    header = records[0]
    if len(set(header)) != len(header):
        print("ERR")
        return
    if G not in header or V not in header:
        print("ERR")
        return
    gi = header.index(G)
    vi = header.index(V)

    sums = {}
    for rec in records[1:]:
        if len(rec) != len(header):
            print("ERR")
            return
        vstr = rec[vi]
        # validate integer: optional -, then digits
        if not vstr:
            print("ERR")
            return
        s = vstr
        if s[0] == '-':
            if len(s) == 1:
                print("ERR")
                return
            s2 = s[1:]
        else:
            s2 = s
        if not s2.isdigit():
            print("ERR")
            return
        # isdigit accepts unicode digits; we need ASCII digits only
        for ch in s2:
            if ch < '0' or ch > '9':
                print("ERR")
                return
        val = int(vstr)
        gval = rec[gi]
        if gval in sums:
            sums[gval] += val
        else:
            sums[gval] = val

    if not sums:
        return

    for k in sorted(sums.keys(), key=lambda x: x.encode('utf-8')):
        print(f"{k}\t{sums[k]}")


if __name__ == '__main__':
    try:
        main()
    except Exception:
        print("ERR")
    sys.exit(0)
