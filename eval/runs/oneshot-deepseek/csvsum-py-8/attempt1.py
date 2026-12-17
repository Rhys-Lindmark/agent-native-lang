import sys


def parse_csv(text):
    records = []
    fields = []
    field_chars = []
    i = 0
    n = len(text)
    in_quotes = False
    field_quoted = False
    field_started = False
    # We need to track whether current field is quoted and validate transitions.
    # State: at field start (no chars yet, not quoted), in unquoted field, in quoted field, after closing quote.

    state = 'field_start'  # field_start, unquoted, quoted, after_quote
    while i < n:
        c = text[i]
        if state == 'field_start':
            if c == '"':
                state = 'quoted'
                field_started = True
                i += 1
            elif c == ',':
                fields.append('')
                i += 1
                # stay in field_start for next field
            elif c == '\n':
                fields.append('')
                records.append(fields)
                fields = []
                i += 1
                # stay in field_start
            elif c == '\r':
                # treat \r\n? The spec says records end with \n. \r would be part of field? 
                # We'll treat \r as a regular char in unquoted field.
                state = 'unquoted'
                field_chars = ['\r']
                i += 1
            else:
                state = 'unquoted'
                field_chars = [c]
                i += 1
        elif state == 'unquoted':
            if c == ',':
                fields.append(''.join(field_chars))
                field_chars = []
                state = 'field_start'
                i += 1
            elif c == '\n':
                fields.append(''.join(field_chars))
                records.append(fields)
                fields = []
                field_chars = []
                state = 'field_start'
                i += 1
            elif c == '"':
                return None  # invalid: quote inside unquoted field
            else:
                field_chars.append(c)
                i += 1
        elif state == 'quoted':
            if c == '"':
                if i + 1 < n and text[i+1] == '"':
                    field_chars.append('"')
                    i += 2
                else:
                    # closing quote
                    state = 'after_quote'
                    i += 1
            else:
                field_chars.append(c)
                i += 1
        elif state == 'after_quote':
            if c == ',':
                fields.append(''.join(field_chars))
                field_chars = []
                state = 'field_start'
                i += 1
            elif c == '\n':
                fields.append(''.join(field_chars))
                records.append(fields)
                fields = []
                field_chars = []
                state = 'field_start'
                i += 1
            else:
                return None  # invalid: char after closing quote
    # end of input
    if state == 'quoted':
        return None  # unclosed quote
    if state == 'after_quote' or state == 'unquoted':
        fields.append(''.join(field_chars))
        records.append(fields)
    elif state == 'field_start':
        # We are at field start at EOF. This means either empty input or trailing comma?
        # If fields is empty and no records, empty input -> no records.
        # If fields non-empty, we have a trailing comma: last field empty.
        # If fields empty but we had previous records? Actually if text ends with \n, state is field_start and fields empty -> no new record.
        # But if text ends with comma, fields has previous fields, we need to append empty field.
        if fields:
            fields.append('')
            records.append(fields)
        # else: nothing (empty input or ends with newline)
    return records


def main():
    data = sys.stdin.read()
    # First line: G V
    # Find first newline
    nl = data.find('\n')
    if nl == -1:
        # no newline: only first line, no CSV data
        first_line = data
        rest = ''
    else:
        first_line = data[:nl]
        rest = data[nl+1:]
    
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
    
    # Filter out records that are a single empty field (empty line)
    filtered = []
    for rec in records:
        if len(rec) == 1 and rec[0] == '':
            continue
        filtered.append(rec)
    
    if not filtered:
        # no data records (only header or nothing)
        # Still need to validate header? The header is the first record.
        # If no records at all, then no header -> invalid? 
        # The task: "The first record is the header." If there are no records, then no header -> invalid? 
        # But "Print nothing if there are no data records." implies header exists but no data.
        # So if filtered is empty, there is no header -> invalid.
        print("ERR")
        return
    
    header = filtered[0]
    # header names must be distinct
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
    for rec in filtered[1:]:
        if len(rec) != ncols:
            print("ERR")
            return
        gval = rec[gi]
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
            digits = s[1:]
        else:
            digits = s
        if not digits.isdigit():
            print("ERR")
            return
        # isdigit allows unicode digits, but spec says digits (0-9). Use all(c in '0123456789' for c in digits)
        if not all('0' <= c <= '9' for c in digits):
            print("ERR")
            return
        val = int(vstr)
        sums[gval] = sums.get(gval, 0) + val
    
    if not sums:
        # no data records
        return
    
    # order by group value in ascending byte order
    for k in sorted(sums.keys(), key=lambda x: x.encode('utf-8')):
        print(f"{k}\t{sums[k]}")


if __name__ == '__main__':
    main()
