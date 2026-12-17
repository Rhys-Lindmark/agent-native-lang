import sys


def parse_csv(text):
    """Parse CSV text into a list of records (each a list of fields).
    Raises ValueError on invalid CSV."""
    records = []
    i = 0
    n = len(text)
    while i < n:
        record = []
        # parse one record
        while True:
            # parse one field
            if i < n and text[i] == '"':
                # quoted field
                i += 1
                buf = []
                while True:
                    if i >= n:
                        raise ValueError("unclosed quote")
                    c = text[i]
                    if c == '"':
                        if i + 1 < n and text[i + 1] == '"':
                            buf.append('"')
                            i += 2
                        else:
                            i += 1
                            # closing quote must be followed by , \n or end
                            if i < n and text[i] not in (',', '\n'):
                                raise ValueError("bad char after quote")
                            break
                    else:
                        buf.append(c)
                        i += 1
                record.append(''.join(buf))
            else:
                # unquoted field
                start = i
                while i < n and text[i] not in (',', '\n'):
                    if text[i] == '"':
                        raise ValueError("quote in unquoted field")
                    i += 1
                record.append(text[start:i])
            # after field: either , or \n or end
            if i < n:
                if text[i] == ',':
                    i += 1
                    continue
                elif text[i] == '\n':
                    i += 1
                    break
                else:
                    raise ValueError("unexpected")
            else:
                break
        # skip empty line: single empty field
        if len(record) == 1 and record[0] == '':
            continue
        records.append(record)
    return records


def is_int(s):
    if not s:
        return False
    if s[0] == '-':
        s = s[1:]
        if not s:
            return False
    return s.isdigit() and all('0' <= c <= '9' for c in s)


def main():
    data = sys.stdin.buffer.read().decode('utf-8', errors='strict')
    try:
        # first line: G V
        nl = data.find('\n')
        if nl == -1:
            first_line = data
            rest = ''
        else:
            first_line = data[:nl]
            rest = data[nl + 1:]
        parts = first_line.split(' ')
        if len(parts) != 2:
            print("ERR")
            return
        G, V = parts
        if G == '' or V == '':
            print("ERR")
            return

        records = parse_csv(rest)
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
        ncols = len(header)

        sums = {}
        for rec in records[1:]:
            if len(rec) != ncols:
                print("ERR")
                return
            val = rec[vi]
            if not is_int(val):
                print("ERR")
                return
            num = int(val)
            key = rec[gi]
            sums[key] = sums.get(key, 0) + num

        if not sums:
            return

        out = []
        for k in sorted(sums.keys(), key=lambda s: s.encode('utf-8')):
            out.append(k + '\t' + str(sums[k]))
        sys.stdout.write('\n'.join(out) + '\n')
    except (ValueError, UnicodeDecodeError):
        print("ERR")


if __name__ == '__main__':
    main()
