import sys


def parse_csv(text):
    """Parse CSV text into a list of records (list of list of str).
    Returns None on invalid input."""
    records = []
    i = 0
    n = len(text)
    while i < n:
        # A record that is a single empty field (empty line) is skipped.
        # We detect this: if current char is '\n' -> skip that line.
        if text[i] == '\n':
            i += 1
            continue
        # Parse one record
        fields = []
        while True:
            # Parse one field
            if i >= n:
                # End of input. Field is empty (unquoted).
                fields.append("")
                break
            if text[i] == '"':
                # Quoted field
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
                            # closing quote
                            i += 1
                            closed = True
                            break
                    else:
                        buf.append(c)
                        i += 1
                if not closed:
                    return None
                # After closing quote must be comma, newline, or end
                if i < n and text[i] not in (',', '\n'):
                    return None
                fields.append(''.join(buf))
            else:
                # Unquoted field
                buf = []
                while i < n:
                    c = text[i]
                    if c == ',' or c == '\n':
                        break
                    if c == '"':
                        return None
                    buf.append(c)
                    i += 1
                fields.append(''.join(buf))
            # Now at comma, newline, or end
            if i < n and text[i] == ',':
                i += 1
                continue  # next field
            elif i < n and text[i] == '\n':
                i += 1
                break  # end of record
            else:
                # end of input
                break
        records.append(fields)
    return records


def main():
    data = sys.stdin.read()
    # First line is "G V"
    # Find first newline
    nl = data.find('\n')
    if nl == -1:
        # No newline: header line must be entire input, but then no CSV body?
        # Actually first line is G V; rest of stdin is CSV text.
        header_line = data
        rest = ""
    else:
        header_line = data[:nl]
        rest = data[nl + 1:]

    parts = header_line.split(' ')
    if len(parts) != 2 or parts[0] == '' or parts[1] == '':
        print("ERR")
        return
    G, V = parts[0], parts[1]
    if G == V:
        # Header names must be distinct; but G and V are names of columns in
        # the CSV header, not necessarily distinct from each other? The task
        # says "the names of the group column and the value column". It's
        # ambiguous, but later: "Header names must be distinct and must
        # include G and V." That refers to CSV header names. G and V could
        # theoretically be equal? If G==V then the header would need to
        # include that name once, but we need two columns. Let's treat
        # G==V as invalid since we can't have two distinct columns with
        # same name (header names must be distinct). Actually if G==V, the
        # header can only contain that name once, so we can't have both a
        # group and value column. So ERR.
        print("ERR")
        return

    records = parse_csv(rest)
    if records is None:
        print("ERR")
        return

    if not records:
        # No header record at all
        print("ERR")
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

    sums = {}
    for rec in records[1:]:
        if len(rec) != len(header):
            print("ERR")
            return
        val_str = rec[vi]
        # integer: optional '-', then digits (at least one digit)
        if val_str == '':
            print("ERR")
            return
        s = val_str
        if s[0] == '-':
            s = s[1:]
        if s == '' or not s.isdigit():
            print("ERR")
            return
        # Note: isdigit() accepts unicode digits; we need ASCII digits only.
        # Let's check explicitly.
        for ch in s:
            if ch < '0' or ch > '9':
                print("ERR")
                return
        val = int(val_str)
        g = rec[gi]
        sums[g] = sums.get(g, 0) + val

    if not sums:
        return

    # Order by group value in ascending byte order.
    # Byte order: compare UTF-8 encoded bytes.
    keys = sorted(sums.keys(), key=lambda x: x.encode('utf-8', errors='surrogatepass'))
    out = []
    for k in keys:
        out.append(k + '\t' + str(sums[k]))
    sys.stdout.write('\n'.join(out) + '\n')


if __name__ == '__main__':
    main()
