import sys


class CSVError(Exception):
    pass


def parse_csv(text: str):
    """Parse CSV text into a list of records (each a list of field strings).

    Records are separated by newlines. A record that is a single empty field
    (an empty line) is skipped. Quoted fields may contain commas and newlines;
    "" inside quotes is a literal quote.
    """
    records = []
    i = 0
    n = len(text)

    while i < n:
        # Parse one record starting at i.
        fields = []
        # If the record is an empty line, skip it.
        if text[i] == "\n":
            i += 1
            continue
        while True:
            # Parse one field.
            if i < n and text[i] == '"':
                # Quoted field.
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
                    raise CSVError("unclosed quote")
                # After closing quote, must be comma, newline, or end of input.
                if i < n and text[i] not in (",", "\n"):
                    raise CSVError("bad char after closing quote")
                fields.append("".join(buf))
            else:
                # Unquoted field.
                buf = []
                while i < n and text[i] not in (",", "\n"):
                    if text[i] == '"':
                        raise CSVError("quote in unquoted field")
                    buf.append(text[i])
                    i += 1
                fields.append("".join(buf))
            # Now at comma, newline, or end.
            if i < n and text[i] == ",":
                i += 1
                continue
            elif i < n and text[i] == "\n":
                i += 1
                break
            else:
                # end of input
                break
        records.append(fields)
    return records


def parse_int(s: str) -> int:
    if not s:
        raise ValueError("empty")
    j = 0
    if s[0] == "-":
        j = 1
        if len(s) == 1:
            raise ValueError("just minus")
    if j >= len(s):
        raise ValueError("no digits")
    for ch in s[j:]:
        if not ("0" <= ch <= "9"):
            raise ValueError("non digit")
    return int(s)


def solve(text: str) -> str:
    # Split first line: "G V"
    nl = text.find("\n")
    if nl == -1:
        first_line = text
        rest = ""
    else:
        first_line = text[:nl]
        rest = text[nl + 1:]

    parts = first_line.split(" ")
    if len(parts) != 2 or parts[0] == "" or parts[1] == "":
        return "ERR"
    G, V = parts[0], parts[1]

    try:
        records = parse_csv(rest)
    except CSVError:
        return "ERR"

    if not records:
        return "ERR"

    header = records[0]
    if len(set(header)) != len(header):
        return "ERR"
    if G not in header or V not in header:
        return "ERR"

    gi = header.index(G)
    vi = header.index(V)

    sums = {}
    for rec in records[1:]:
        if len(rec) != len(header):
            return "ERR"
        try:
            val = parse_int(rec[vi])
        except ValueError:
            return "ERR"
        key = rec[gi]
        sums[key] = sums.get(key, 0) + val

    if not sums:
        return ""

    # Sort by group value in ascending byte order.
    keys = sorted(sums.keys(), key=lambda s: s.encode("utf-8"))
    lines = [f"{k}\t{sums[k]}" for k in keys]
    return "\n".join(lines) + "\n"


def selftest():
    # Basic example
    ex = 'city amount\ncity,amount\nParis,3\n"Rome, IT",4\nParis,-1\n'
    assert solve(ex) == "Paris\t2\nRome, IT\t4\n"

    # No data records -> print nothing
    assert solve("g v\ng,v\n") == ""
    assert solve("g v\ng,v") == ""

    # Empty line skipped
    assert solve("g v\ng,v\n\na,1\n\nb,2\n") == "a\t1\nb\t2\n"

    # Quoted with comma and newline
    assert solve('g v\ng,v\n"a,b",1\n"c\nd",2\n') == "a,b\t1\nc\nd\t2\n"

    # Escaped quotes
    assert solve('g v\ng,v\n"a""b",5\n') == 'a"b\t5\n'

    # Negative numbers and zero
    assert solve("g v\ng,v\nx,-3\ny,0\nx,3\n") == "x\t0\ny\t0\n"

    # Byte order sorting: uppercase before lowercase
    assert solve("g v\ng,v\nb,1\nA,2\na,3\nB,4\n") == "A\t2\nB\t4\na\t3\nb\t1\n"

    # Invalid: header missing V
    assert solve("g x\ng,x\n") == "ERR"

    # Invalid: duplicate header
    assert solve("g g\ng,g\n") == "ERR"

    # Invalid: wrong field count
    assert solve("g v\ng,v\na,1,2\n") == "ERR"

    # Invalid: non-integer value
    assert solve("g v\ng,v\na,1.5\n") == "ERR"
    assert solve("g v\ng,v\na,\n") == "ERR"
    assert solve("g v\ng,v\na,+\n") == "ERR"
    assert solve("g v\ng,v\na,-x\n") == "ERR"

    # Invalid: quote in unquoted field
    assert solve('g v\ng,v\na"b,1\n') == "ERR"

    # Invalid: unclosed quote
    assert solve('g v\ng,v\n"abc,1\n') == "ERR"

    # Invalid: junk after closing quote
    assert solve('g v\ng,v\n"abc"x,1\n') == "ERR"

    # Invalid: bad first line
    assert solve("g\n") == "ERR"
    assert solve("g v w\n") == "ERR"

    # Valid: quoted header names
    assert solve('"g,1" v\n"g,1",v\nx,7\n') == "x\t7\n"


if __name__ == "__main__":
    data = sys.stdin.read()
    sys.stdout.write(solve(data))
