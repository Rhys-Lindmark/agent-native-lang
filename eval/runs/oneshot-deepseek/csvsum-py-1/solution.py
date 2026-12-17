import sys

def parse_csv(text):
    records = []
    i = 0
    n = len(text)
    while i < n:
        fields = []
        record_valid = True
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
                        else:
                            i += 1
                            closed = True
                            break
                    else:
                        buf.append(c)
                        i += 1
                if not closed:
                    return None
                # after closing quote must be , \n or EOF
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
            elif i == n:
                break
            else:
                return None
        # skip single empty field record
        if len(fields) == 1 and fields[0] == '':
            continue
        records.append(fields)
    return records

def main():
    data = sys.stdin.read()
    if not data:
        print("ERR")
        return
    # first line: G V
    first_nl = data.find('\n')
    if first_nl == -1:
        header_line = data
        rest = ''
    else:
        header_line = data[:first_nl]
        rest = data[first_nl+1:]
    parts = header_line.split(' ')
    if len(parts) != 2 or not parts[0] or not parts[1]:
        print("ERR")
        return
    G, V = parts
    if G == V:
        print("ERR")
        return
    records = parse_csv(rest)
    if records is None or len(records) == 0:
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
        val = rec[vi]
        # integer check
        if val == '':
            print("ERR")
            return
        s = val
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
        num = int(val)
        gval = rec[gi]
        sums[gval] = sums.get(gval, 0) + num
    if not sums:
        return
    for k in sorted(sums.keys(), key=lambda x: x.encode()):
        sys.stdout.write(f"{k}\t{sums[k]}\n")

if __name__ == "__main__":
    main()
