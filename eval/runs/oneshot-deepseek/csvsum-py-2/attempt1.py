import sys


def parse_csv(text):
    records = []
    fields = []
    i = 0
    n = len(text)

    while i < n:
        # At the start of a field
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
                        i += 1
                        closed = True
                        break
                else:
                    buf.append(c)
                    i += 1
            if not closed:
                raise ValueError("Unclosed quote")
            # After closing quote, must be comma, newline, or end of input
            if i < n and text[i] not in (',', '\n'):
                raise ValueError("Invalid character after closing quote")
            fields.append(''.join(buf))
        else:
            # Unquoted field
            start = i
            while i < n and text[i] not in (',', '\n'):
                if text[i] == '"':
                    raise ValueError("Quote inside unquoted field")
                i += 1
            fields.append(text[start:i])

        # Now at end of field: either comma, newline, or end of input
        if i < n and text[i] == ',':
            i += 1
            continue
        elif i < n and text[i] == '\n':
            i += 1
            records.append(fields)
            fields = []
            continue
        else:
            # End of input
            records.append(fields)
            fields = []
            break

    # If we ended with a trailing comma (empty last field), fields is non-empty
    if fields:
        records.append(fields)

    return records


def main():
    data = sys.stdin.read()

    # First line: G V
    first_nl = data.find('\n')
    if first_nl == -1:
        header_line = data
        rest = ''
    else:
        header_line = data[:first_nl]
        rest = data[first_nl + 1:]

    parts = header_line.split(' ')
    if len(parts) != 2 or not parts[0] or not parts[1]:
        print("ERR")
        return
    G, V = parts

    if G == V:
        print("ERR")
        return

    try:
        records = parse_csv(rest)
    except ValueError:
        print("ERR")
        return

    # Filter out records that are a single empty field (empty line)
    filtered = []
    for rec in records:
        if len(rec) == 1 and rec[0] == '':
            continue
        filtered.append(rec)
    records = filtered

    if not records:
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
    ncols = len(header)

    for rec in records[1:]:
        if len(rec) != ncols:
            print("ERR")
            return
        vstr = rec[vi]
        # Validate integer: optional '-', then digits
        if not vstr:
            print("ERR")
            return
        s = vstr
        if s[0] == '-':
            s = s[1:]
        if not s or not s.isdigit():
            print("ERR")
            return
        val = int(vstr)
        g = rec[gi]
        sums[g] = sums.get(g, 0) + val

    if not sums:
        # No data records -> print nothing
        return

    # Sort by group value in ascending byte order
    out_lines = []
    for g in sorted(sums.keys(), key=lambda x: x.encode('utf-8')):
        out_lines.append(f"{g}\t{sums[g]}")
    sys.stdout.write('\n'.join(out_lines) + '\n')


if __name__ == '__main__':
    main()
