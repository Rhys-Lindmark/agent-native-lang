import sys

def main():
    data = sys.stdin.read()
    
    # Parse first line: G V
    # The first line is separated by newline from the rest
    if not data:
        print("ERR")
        return
    
    # Find the first newline
    nl_pos = data.find('\n')
    if nl_pos == -1:
        # No newline, entire input is just "G V" with no CSV? 
        # But we need at least a header record. So this is invalid.
        print("ERR")
        return
    
    first_line = data[:nl_pos]
    rest = data[nl_pos+1:]
    
    # Parse first line: two names separated by one space
    parts = first_line.split(' ')
    if len(parts) != 2 or parts[0] == '' or parts[1] == '':
        print("ERR")
        return
    
    G_name = parts[0]
    V_name = parts[1]
    
    # Now parse the CSV records from `rest`
    # We need to implement a proper CSV parser that handles quoted fields
    # Records end with \n; last record may lack it.
    # Empty line (single empty field) is skipped.
    
    def parse_csv_records(text):
        """Parse text into list of records, where each record is a list of fields."""
        records = []
        i = 0
        n = len(text)
        
        while i < n:
            # Start of a new record
            fields = []
            field_start = i
            
            while True:
                # Parse one field starting at i
                if i >= n:
                    break
                
                if text[i] == '"':
                    # Quoted field
                    i += 1  # skip opening quote
                    field_chars = []
                    closed = False
                    while i < n:
                        if text[i] == '"':
                            if i + 1 < n and text[i+1] == '"':
                                # Escaped quote
                                field_chars.append('"')
                                i += 2
                            else:
                                # Closing quote
                                closed = True
                                i += 1
                                break
                        else:
                            field_chars.append(text[i])
                            i += 1
                    
                    if not closed:
                        return None  # Invalid: unclosed quote
                    
                    # After closing quote, must be comma, newline, or end of input
                    if i < n:
                        if text[i] == ',':
                            # Comma follows quoted field - good
                            fields.append(''.join(field_chars))
                            i += 1  # skip comma
                            # Continue to next field in same record
                            continue
                        elif text[i] == '\n':
                            # Newline follows quoted field - end of record
                            fields.append(''.join(field_chars))
                            i += 1  # skip newline
                            records.append(fields)
                            break
                        else:
                            # Invalid character after closing quote
                            return None
                    else:
                        # End of input after quoted field
                        fields.append(''.join(field_chars))
                        records.append(fields)
                        break
                else:
                    # Unquoted field
                    field_chars = []
                    while i < n and text[i] != ',' and text[i] != '\n':
                        if text[i] == '"':
                            # Quote inside unquoted field is invalid
                            return None
                        field_chars.append(text[i])
                        i += 1
                    
                    field_value = ''.join(field_chars)
                    
                    if i < n and text[i] == ',':
                        # More fields in this record
                        fields.append(field_value)
                        i += 1  # skip comma
                        continue
                    elif i < n and text[i] == '\n':
                        # End of record
                        fields.append(field_value)
                        i += 1  # skip newline
                        records.append(fields)
                        break
                    else:
                        # End of input
                        fields.append(field_value)
                        records.append(fields)
                        break
            
            # Check for empty record (single empty field from an empty line)
            # An empty line means we had nothing between newlines, which would result in
            # a record with one field that is empty string ""
            # Actually, let's think: if we have "\n\n", the second \n starts a new record.
            # At i pointing to start of empty field, text[i] could be '\n' or end.
            # If it's '\n', then we enter the unquoted branch, field_chars stays empty,
            # we see '\n', append empty field, advance past '\n', add record [""] .
            # We need to skip such records.
            
            # Handle the case where we might have consumed up to end without adding a record properly
            # This loop structure should handle it.
        
        # Filter out empty-line records (records with exactly one field that is empty)
        filtered = []
        for rec in records:
            if len(rec) == 1 and rec[0] == '':
                continue
            filtered.append(rec)
        
        return filtered
    
    records = parse_csv_records(rest)
    if records is None:
        print("ERR")
        return
    
    if len(records) == 0:
        # No records at all, but we need at least a header
        print("ERR")
        return
    
    header = records[0]
    
    # Header names must be distinct and include G and V
    if len(header) != len(set(header)):
        print("ERR")
        return
    
    if G_name not in header or V_name not in header:
        print("ERR")
        return
    
    g_idx = header.index(G_name)
    v_idx = header.index(V_name)
    
    num_fields = len(header)
    
    sums = {}
    
    for rec in records[1:]:
        if len(rec) != num_fields:
            print("ERR")
            return
        
        v_str = rec[v_idx]
        # Validate integer: optional '-', then digits, at least one digit
        if not v_str:
            print("ERR")
            return
        start = 0
        if v_str[0] == '-':
            start = 1
            if len(v_str) == 1:
                print("ERR")
                return
        for c in v_str[start:]:
            if c < '0' or c > '9':
                print("ERR")
                return
        
        try:
            v_val = int(v_str)
        except ValueError:
            print("ERR")
            return
        
        g_val = rec[g_idx]
        sums[g_val] = sums.get(g_val, 0) + v_val
    
    if not sums:
        # No data records (only header was present)
        return
    
    # Sort by group value in ascending byte order
    sorted_groups = sorted(sums.keys(), key=lambda s: s.encode('utf-8'))
    
    for g in sorted_groups:
        print(f"{g}\t{sums[g]}")

if __name__ == '__main__':
    main()
