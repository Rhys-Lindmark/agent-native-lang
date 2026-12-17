import re
import sys

# Work on raw bytes: every special character (",", '"', "\n", " ") is ASCII,
# and UTF-8 multibyte sequences never contain ASCII bytes, so parsing bytes is
# equivalent to parsing characters and keeps the sort in byte order.

INT = re.compile(rb"-?[0-9]+")


class Bad(Exception):
    pass


def parse(text):
    """Parse CSV text into records. Each record is a list of (value, quoted)."""
    n = len(text)
    i = 0
    records = []
    while i < n:
        fields = []
        while True:
            if i < n and text[i] == 34:  # quoted field
                i += 1
                buf = bytearray()
                while True:
                    j = text.find(b'"', i)
                    if j == -1:
                        raise Bad()  # unclosed quote
                    buf += text[i:j]
                    if j + 1 < n and text[j + 1] == 34:  # "" -> "
                        buf += b'"'
                        i = j + 2
                    else:
                        i = j + 1
                        break
                if i < n and text[i] not in (44, 10):
                    raise Bad()  # closing quote must precede , newline or EOF
                fields.append((bytes(buf), True))
            else:  # unquoted field
                j = i
                while j < n and text[j] not in (44, 10):
                    if text[j] == 34:
                        raise Bad()  # quote inside unquoted field
                    j += 1
                fields.append((text[i:j], False))
                i = j
            if i >= n:
                break  # end of input ends the record
            c = text[i]
            i += 1
            if c == 10:  # newline ends the record
                break
            # c == 44: comma, next field follows
        records.append(fields)
    return records


def is_blank(rec):
    return len(rec) == 1 and rec[0][0] == b"" and not rec[0][1]


def solve(data):
    nl = data.find(b"\n")
    if nl == -1:
        raise Bad()  # no header record at all
    first = data[:nl]
    rest = data[nl + 1:]

    parts = first.split(b" ")
    if len(parts) != 2:
        raise Bad()
    gname, vname = parts

    recs = [r for r in parse(rest) if not is_blank(r)]
    if not recs:
        raise Bad()  # no header

    header = [f[0] for f in recs[0]]
    if len(set(header)) != len(header):
        raise Bad()
    if gname not in header or vname not in header:
        raise Bad()
    gi = header.index(gname)
    vi = header.index(vname)

    sums = {}
    for r in recs[1:]:
        if len(r) != len(header):
            raise Bad()
        v = r[vi][0]
        if not INT.fullmatch(v):
            raise Bad()
        g = r[gi][0]
        sums[g] = sums.get(g, 0) + int(v)

    out = bytearray()
    for g in sorted(sums):
        out += g + b"\t" + str(sums[g]).encode("ascii") + b"\n"
    return bytes(out)


def main():
    data = sys.stdin.buffer.read()
    try:
        out = solve(data)
    except Bad:
        out = b"ERR\n"
    sys.stdout.buffer.write(out)


if __name__ == "__main__":
    main()
