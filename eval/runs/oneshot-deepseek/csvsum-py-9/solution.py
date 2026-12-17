import sys


def parse_csv(text):
    """Parse CSV text into a list of records (lists of fields).
    Returns None on any syntax error."""
    records = []
    i = 0
    n = len(text)
    field = []
    record = []
    in_quotes = False
    # state: 'start' (at start of field), 'unquoted', 'quoted', 'after_quote'
    state = 'start'
    field_started = False

    def end_field():
        nonlocal field, record, state
        record.append(''.join(field))
        field = []
        state = 'start'

    def end_record():
        nonlocal record
        end_field()
        records.append(record)
        record = []

    while i < n:
        c = text[i]
        if state == 'quoted':
            if c == '"':
                # check next char
                if i + 1 < n and text[i + 1] == '"':
                    field.append('"')
                    i += 2
                    continue
                else:
                    state = 'after_quote'
                    i += 1
                    continue
            else:
                field.append(c)
                i += 1
                continue
        elif state == 'after_quote':
            if c == ',':
                end_field()
                i += 1
                continue
            elif c == '\n':
                end_record()
                i += 1
                continue
            else:
                # invalid: quote followed by something other than , or newline or EOF
                return None
        elif state == 'start':
            if c == '"':
                state = 'quoted'
                i += 1
                continue
            elif c == ',':
                end_field()
                i += 1
                continue
            elif c == '\n':
                end_record()
                i += 1
                continue
            else:
                field.append(c)
                state = 'unquoted'
                i += 1
                continue
        elif state == 'unquoted':
            if c == ',':
                end_field()
                i += 1
                continue
            elif c == '\n':
                end_record()
                i += 1
                continue
            elif c == '"':
                return None
            else:
                field.append(c)
                i += 1
                continue

    # end of input
    if state == 'quoted':
        return None
    if state == 'after_quote':
        end_record()
    elif state == 'start':
        # empty field at end (e.g., trailing comma or empty input tail)
        # If we have a pending record or field, finish it.
        if record or field:
            end_record()
    elif state == 'unquoted':
        end_record()

    return records


def main():
    data = sys.stdin.read()
    if not data:
        print("ERR")
        return

    # First line: G V
    nl = data.find('\n')
    if nl == -1:
        first_line = data
        rest = ''
    else:
        first_line = data[:nl]
        rest = data[nl + 1:]

    parts = first_line.split(' ')
    if len(parts) != 2 or not parts[0] or not parts[1]:
        print("ERR")
        return
    G, V = parts[0], parts[1]
    if G == V:
        print("ERR")
        return

    records = parse_csv(rest)
    if records is None:
        print("ERR")
        return

    # Filter out records that are a single empty field (empty lines)
    filtered = []
    for rec in records:
        if len(rec) == 1 and rec[0] == '':
            continue
        filtered.append(rec)

    if not filtered:
        # No header at all -> invalid (header required)
        print("ERR")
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
    ncols = len(header)

    totals = {}
    for rec in filtered[1:]:
        if len(rec) != ncols:
            print("ERR")
            return
        vstr = rec[vi]
        # validate integer
        if not vstr:
            print("ERR")
            return
        s = vstr
        if s[0] == '-':
            if len(s) == 1:
                print("ERR")
                return
            digits = s[1:]
        else:
            digits = s
        if not digits.isdigit():
            print("ERR")
            return
        val = int(s)
        gval = rec[gi]
        totals[gval] = totals.get(gval, 0) + val

    if not totals:
        return

    out_lines = []
    for k in sorted(totals.keys(), key=lambda x: x.encode('utf-8')):
        out_lines.append(k + '\t' + str(totals[k]))
    sys.stdout.write('\n'.join(out_lines) + '\n')


if __name__ == '__main__':
    main()
