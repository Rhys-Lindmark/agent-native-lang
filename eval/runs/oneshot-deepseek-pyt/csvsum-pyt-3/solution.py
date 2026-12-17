import sys
import re


def parse_csv(text):
    records = []
    i = 0
    n = len(text)
    while i < n:
        record_start = i
        fields = []
        while True:
            if i < n and text[i] == '"':
                i += 1
                field_chars = []
                while True:
                    if i >= n:
                        raise ValueError("Unclosed quote")
                    if text[i] == '"':
                        if i + 1 < n and text[i + 1] == '"':
                            field_chars.append('"')
                            i += 2
                        else:
                            i += 1
                            if i < n and text[i] not in (',', '\n'):
                                raise ValueError("Invalid character after closing quote")
                            break
                    else:
                        field_chars.append(text[i])
                        i += 1
                field = ''.join(field_chars)
            else:
                field_chars = []
                while i < n and text[i] not in (',', '\n'):
                    if text[i] == '"':
                        raise ValueError("Quote in unquoted field")
                    field_chars.append(text[i])
                    i += 1
                field = ''.join(field_chars)
            fields.append(field)
            if i < n and text[i] == ',':
                i += 1
                continue
            elif i < n and text[i] == '\n':
                i += 1
                break
            elif i >= n:
                break
            else:
                raise ValueError("Unexpected character")
        record_end = i
        raw_record = text[record_start:record_end]
        if raw_record == '' or raw_record == '\n':
            continue
        records.append(fields)
    return records


def solve(input_text):
    lines = input_text.split('\n', 1)
    if len(lines) < 2:
        return "ERR"
    first_line = lines[0]
    csv_text = lines[1]
    parts = first_line.split(' ')
    if len(parts) != 2 or parts[0] == '' or parts[1] == '':
        return "ERR"
    G, V = parts
    try:
        records = parse_csv(csv_text)
    except ValueError:
        return "ERR"
    if not records:
        return "ERR"
    header = records[0]
    if len(set(header)) != len(header):
        return "ERR"
    if G not in header or V not in header:
        return "ERR"
    g_idx = header.index(G)
    v_idx = header.index(V)
    sums = {}
    for rec in records[1:]:
        if len(rec) != len(header):
            return "ERR"
        v_str = rec[v_idx]
        if not re.fullmatch(r'-?\d+', v_str):
            return "ERR"
        v_val = int(v_str)
        g_val = rec[g_idx]
        sums[g_val] = sums.get(g_val, 0) + v_val
    if not sums:
        return ""
    sorted_groups = sorted(sums.keys(), key=lambda s: s.encode('utf-8'))
    out_lines = []
    for g in sorted_groups:
        out_lines.append(f"{g}\t{sums[g]}")
    return "\n".join(out_lines)


def selftest():
    # parse_csv tests
    assert parse_csv("\n") == []
    assert parse_csv("a,b\n\nc,d\n") == [["a", "b"], ["c", "d"]]
    assert parse_csv('"a,b",c\n') == [["a,b", "c"]]
    assert parse_csv('"a\nb",c\n') == [["a\nb", "c"]]
    assert parse_csv('"a""b",c\n') == [['a"b', "c"]]
    assert parse_csv('"a",b\n') == [["a", "b"]]
    assert parse_csv('"a"\n') == [["a"]]
    assert parse_csv('"a"') == [["a"]]
    assert parse_csv('a,\n') == [["a", ""]]
    assert parse_csv(',a\n') == [["", "a"]]
    assert parse_csv('a,,b\n') == [["a", "", "b"]]
    assert parse_csv(',\n') == [["", ""]]
    assert parse_csv(',') == [["", ""]]
    assert parse_csv('""\n') == [[""]]
    assert parse_csv('""') == [[""]]
    assert parse_csv('"",""\n') == [["", ""]]
    assert parse_csv('","\n') == [[","]]
    assert parse_csv('"\n"\n') == [["\n"]]
    assert parse_csv('""""\n') == [['"']]
    assert parse_csv('"a\nb",c\n"d\ne",f\n') == [["a\nb", "c"], ["d\ne", "f"]]

    # parse_csv invalid cases
    for bad in ['a"b,c\n', '"a,b\n', '"a"b,c\n']:
        try:
            parse_csv(bad)
            assert False, "should have raised: " + repr(bad)
        except ValueError:
            pass

    # solve: example
    inp = "city amount\ncity,amount\nParis,3\n\"Rome, IT\",4\nParis,-1\n"
    assert solve(inp) == "Paris\t2\nRome, IT\t4"

    # no data records
    assert solve("city amount\ncity,amount\n") == ""

    # invalid header
    assert solve("city amount\ncity,other\nParis,3\n") == "ERR"
    assert solve("city city\ncity,city\nParis,3\n") == "ERR"
    assert solve("x x\nx,x\n1,2\n") == "ERR"

    # invalid V
    assert solve("city amount\ncity,amount\nParis,3.5\n") == "ERR"
    assert solve("city amount\ncity,amount\nParis,\n") == "ERR"
    assert solve("g v\ng,v\na,+5\n") == "ERR"
    assert solve("g v\ng,v\na, 5\n") == "ERR"
    assert solve("g v\ng,v\na,-\n") == "ERR"

    # wrong field count
    assert solve("city amount\ncity,amount\nParis,3,extra\n") == "ERR"

    # negative sums
    assert solve("g v\ng,v\na,-5\na,-3\nb,10\n") == "a\t-8\nb\t10"

    # byte-order sort (non-ASCII)
    assert solve("g v\ng,v\né,1\nz,2\n") == "z\t2\né\t1"

    # first line format
    assert solve("city  amount\ncity,amount\nParis,3\n") == "ERR"
    assert solve("cityamount\ncity,amount\nParis,3\n") == "ERR"
    assert solve("\ncity,amount\nParis,3\n") == "ERR"
    assert solve("g\tv\ng,v\na,1\n") == "ERR"
    assert solve("g v \ng,v\na,1\n") == "ERR"
    assert solve(" g v\ng,v\na,1\n") == "ERR"

    # empty line in middle skipped
    assert solve("g v\ng,v\na,1\n\nb,2\n") == "a\t1\nb\t2"

    # quoted empty group value
    assert solve('g v\ng,v\n"",1\n') == "\t1"
    assert solve("g v\ng,v\n,1\n") == "\t1"

    # quoted group values
    assert solve('g v\ng,v\n"a\nb",5\n') == "a\nb\t5"
    assert solve('g v\ng,v\n"a,b",5\n') == "a,b\t5"
    assert solve('g v\ng,v\n"a""b",5\n') == 'a"b\t5'

    # invalid CSV in solve
    assert solve('g v\ng,v\na"b,5\n') == "ERR"
    assert solve('g v\ng,v\n"a,5\n') == "ERR"
    assert solve('g v\ng,v\n"a"b,5\n') == "ERR"

    # header with duplicate
    assert solve("g v\ng,g,v\n1,2,3\n") == "ERR"
    assert solve("g v\ng,v,,\na,1,2,3\n") == "ERR"

    # G and V different columns
    assert solve("g v\ng,v\na,1\nb,2\na,3\n") == "a\t4\nb\t2"

    # last record without newline
    assert solve("g v\ng,v\na,1\nb,2") == "a\t1\nb\t2"

    # no header record
    assert solve("g v\n") == "ERR"
    assert solve("g v\n\n\n") == "ERR"

    # header only
    assert solve("g v\ng,v\n") == ""

    # quoted header names
    assert solve('g v\n"g","v"\na,1\n') == "a\t1"

    # leading zeros
    assert solve("g v\ng,v\na,007\n") == "a\t7"

    # multiple groups sorted
    assert solve("g v\ng,v\nb,1\na,2\nc,3\n") == "a\t2\nb\t1\nc\t3"

    # large integer
    assert solve("g v\ng,v\na,1000000000000000000000\n") == "a\t1000000000000000000000"

    # negative zero
    assert solve("g v\ng,v\na,-0\n") == "a\t0"

    # extra empty-named column in header
    assert solve("g v\ng,v,\na,1,2\n") == "a\t1"


if __name__ == "__main__":
    data = sys.stdin.read()
    result = solve(data)
    if result:
        sys.stdout.write(result)
        if not result.endswith("\n"):
            sys.stdout.write("\n")
