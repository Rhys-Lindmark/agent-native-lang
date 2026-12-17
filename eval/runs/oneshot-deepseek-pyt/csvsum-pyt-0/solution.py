import sys

def parse_csv(text):
    records = []
    current_record = []
    current_field = []
    in_quotes = False
    after_closing_quote = False
    field_started = False
    record_started = False
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if in_quotes:
            if c == '"':
                if i + 1 < n and text[i + 1] == '"':
                    current_field.append('"')
                    i += 2
                    continue
                else:
                    in_quotes = False
                    after_closing_quote = True
                    i += 1
                    continue
            else:
                current_field.append(c)
                i += 1
                continue
        if after_closing_quote:
            if c == ',':
                current_record.append(''.join(current_field))
                current_field = []
                field_started = False
                after_closing_quote = False
                i += 1
                continue
            elif c == '\n':
                current_record.append(''.join(current_field))
                current_field = []
                field_started = False
                after_closing_quote = False
                records.append(current_record)
                current_record = []
                record_started = False
                i += 1
                continue
            else:
                raise ValueError("Invalid character after closing quote")
        if c == '"':
            if field_started:
                raise ValueError("Quote in unquoted field")
            in_quotes = True
            field_started = True
            record_started = True
            i += 1
            continue
        if c == ',':
            current_record.append(''.join(current_field))
            current_field = []
            field_started = False
            record_started = True
            i += 1
            continue
        if c == '\n':
            if not record_started:
                i += 1
                continue
            current_record.append(''.join(current_field))
            current_field = []
            field_started = False
            records.append(current_record)
            current_record = []
            record_started = False
            i += 1
            continue
        current_field.append(c)
        field_started = True
        record_started = True
        i += 1
    if in_quotes:
        raise ValueError("Unclosed quote")
    if after_closing_quote:
        current_record.append(''.join(current_field))
        current_field = []
        field_started = False
        after_closing_quote = False
        records.append(current_record)
        current_record = []
        record_started = False
    elif field_started or record_started:
        current_record.append(''.join(current_field))
        current_field = []
        field_started = False
        records.append(current_record)
        current_record = []
        record_started = False
    return records

def is_integer(s):
    if not s:
        return False
    if s[0] == '-':
        s = s[1:]
        if not s:
            return False
    return s.isascii() and s.isdigit()

def process(input_str):
    lines = input_str.split('\n', 1)
    first_line = lines[0]
    rest = lines[1] if len(lines) > 1 else ""
    parts = first_line.split(' ')
    if len(parts) != 2:
        return "ERR"
    G, V = parts
    if not G or not V:
        return "ERR"
    try:
        records = parse_csv(rest)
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
    data = records[1:]
    if not data:
        return ""
    sums = {}
    for rec in data:
        if len(rec) != len(header):
            return "ERR"
        v_str = rec[v_idx]
        if not is_integer(v_str):
            return "ERR"
        v_val = int(v_str)
        g_val = rec[g_idx]
        sums[g_val] = sums.get(g_val, 0) + v_val
    sorted_groups = sorted(sums.keys(), key=lambda s: s.encode('utf-8'))
    out_lines = []
    for g in sorted_groups:
        out_lines.append(f"{g}\t{sums[g]}")
    return "\n".join(out_lines)

def selftest():
    # Basic example
    inp = "city amount\ncity,amount\nParis,3\n\"Rome, IT\",4\nParis,-1\n"
    assert process(inp) == "Paris\t2\nRome, IT\t4"
    # No data records
    inp = "city amount\ncity,amount\n"
    assert process(inp) == ""
    # Empty line skipped
    inp = "city amount\ncity,amount\n\nParis,3\n"
    assert process(inp) == "Paris\t3"
    # Quoted field with comma
    inp = "g v\ng,v\n\"a,b\",1\n"
    assert process(inp) == "a,b\t1"
    # Quoted field with newline
    inp = "g v\ng,v\n\"a\nb\",2\n"
    assert process(inp) == "a\nb\t2"
    # Escaped quote
    inp = "g v\ng,v\n\"a\"\"b\",3\n"
    assert process(inp) == 'a"b\t3'
    # Negative number
    inp = "g v\ng,v\nx,-5\n"
    assert process(inp) == "x\t-5"
    # Sorting by byte order
    inp = "g v\ng,v\nb,1\na,2\n"
    assert process(inp) == "a\t2\nb\t1"
    # Invalid: unclosed quote
    inp = "g v\ng,v\n\"abc,1\n"
    assert process(inp) == "ERR"
    # Invalid: quote in unquoted field
    inp = "g v\ng,v\na\"b,1\n"
    assert process(inp) == "ERR"
    # Invalid: quoted field not at start
    inp = "g v\ng,v\na\"b\",1\n"
    assert process(inp) == "ERR"
    # Invalid: after closing quote not comma/newline/EOF
    inp = "g v\ng,v\n\"a\"b,1\n"
    assert process(inp) == "ERR"
    # Invalid: header missing G
    inp = "g v\nx,v\na,1\n"
    assert process(inp) == "ERR"
    # Invalid: header missing V
    inp = "g v\ng,x\na,1\n"
    assert process(inp) == "ERR"
    # Invalid: duplicate header names
    inp = "g v\ng,g\na,1\n"
    assert process(inp) == "ERR"
    # Invalid: field count mismatch
    inp = "g v\ng,v\na,1,2\n"
    assert process(inp) == "ERR"
    # Invalid: V not integer
    inp = "g v\ng,v\na,1.5\n"
    assert process(inp) == "ERR"
    # Invalid: V is +5
    inp = "g v\ng,v\na,+5\n"
    assert process(inp) == "ERR"
    # Invalid: first line not two parts
    inp = "g v extra\ng,v\na,1\n"
    assert process(inp) == "ERR"
    # Empty line at start of CSV
    inp = "g v\n\ng,v\na,1\n"
    assert process(inp) == "a\t1"
    # Quoted empty field is not skipped
    inp = "g v\ng,v\n\"\",1\n"
    assert process(inp) == "\t1"
    # Multiple groups
    inp = "g v\ng,v\na,1\nb,2\na,3\n"
    assert process(inp) == "a\t4\nb\t2"

if __name__ == "__main__":
    input_str = sys.stdin.read()
    result = process(input_str)
    if result:
        sys.stdout.write(result + "\n")
