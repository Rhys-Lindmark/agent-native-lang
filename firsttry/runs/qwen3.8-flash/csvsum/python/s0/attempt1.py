import sys


def parse_csv_line(line):
    """Parse a single CSV line, handling quoted fields.
    
    Returns (fields, error) where fields is a list of strings and error is True if invalid.
    """
    fields = []
    i = 0
    n = len(line)
    
    while i < n:
        # Start of a field
        if i >= n:
            break
            
        if line[i] == '"':
            # Quoted field
            i += 1  # skip opening quote
            field_chars = []
            closed = False
            while i < n:
                if line[i] == '"':
                    if i + 1 < n and line[i + 1] == '"':
                        # Escaped quote
                        field_chars.append('"')
                        i += 2
                    else:
                        # Closing quote
                        closed = True
                        i += 1
                        break
                else:
                    field_chars.append(line[i])
                    i += 1
            if not closed:
                return None, True  # Quote never closed
            # After closing quote, must be comma, end of line, or newline
            if i < n and line[i] != ',':
                return None, True  # Invalid: quote followed by something other than comma/end
            fields.append(''.join(field_chars))
            if i < n and line[i] == ',':
                i += 1  # skip comma
                # If we're at the end after a comma, there's an empty field coming
                if i >= n:
                    fields.append('')
        else:
            # Unquoted field
            start = i
            while i < n and line[i] != ',':
                if line[i] == '"':
                    # A " inside an unquoted field is invalid
                    return None, True
                i += 1
            fields.append(line[start:i])
            if i < n and line[i] == ',':
                i += 1  # skip comma
                # If we're at the end after a comma, there's an empty field coming
                if i >= n:
                    fields.append('')
    
    return fields, False


def is_valid_integer(s):
    """Check if string s is a valid integer: optional '-' then digits."""
    if not s:
        return False
    idx = 0
    if s[0] == '-':
        idx = 1
        if idx >= len(s):
            return False
    for j in range(idx, len(s)):
        if s[j] < '0' or s[j] > '9':
            return False
    return True


def main():
    data = sys.stdin.read()
    
    # Split into lines preserving structure
    # Records end with \n; last record may lack it.
    # We need to handle newlines within quoted fields carefully.
    # But the spec says records end with \n, and quoted fields can contain literal newlines.
    # This means we cannot simply split on \n because quoted fields may span multiple lines.
    
    # Let's re-read the spec: "Records end with a newline (\n); the last record may lack it."
    # "A field may be quoted with ": inside quotes, commas and newlines are literal"
    # So newlines inside quoted fields are part of the field, not record separators.
    
    # We need to parse the entire input as a stream of characters, identifying records properly.
    
    # Alternative approach: parse character by character, building records.
    
    records = []
    current_field = []
    current_record = []
    in_quotes = False
    i = 0
    n = len(data)
    
    while i < n:
        ch = data[i]
        
        if in_quotes:
            if ch == '"':
                if i + 1 < n and data[i + 1] == '"':
                    # Escaped quote
                    current_field.append('"')
                    i += 2
                else:
                    # End of quoted section
                    in_quotes = False
                    i += 1
            else:
                current_field.append(ch)
                i += 1
        else:
            if ch == '"':
                # Start of quoted field - but only if at beginning of field
                if len(current_field) == 0:
                    in_quotes = True
                    i += 1
                else:
                    # A " inside an unquoted field is invalid
                    print("ERR")
                    return
            elif ch == ',':
                # Field separator
                current_record.append(''.join(current_field))
                current_field = []
                i += 1
            elif ch == '\n':
                # Record separator
                current_record.append(''.join(current_field))
                current_field = []
                records.append(current_record)
                current_record = []
                i += 1
            else:
                current_field.append(ch)
                i += 1
    
    # Handle the last record (may not end with \n)
    if current_field or current_record:
        current_record.append(''.join(current_field))
        records.append(current_record)
    
    # Now process records
    # Filter out empty records (single empty field from empty line)
    filtered_records = []
    for rec in records:
        # A record that is a single empty field (an empty line) is skipped.
        if len(rec) == 1 and rec[0] == '':
            continue
        filtered_records.append(rec)
    
    if len(filtered_records) == 0:
        print("ERR")
        return
    
    # First line of stdin is "G V"
    # Wait, let me re-read the task.
    # "Input: the first line is `G V`: the names of the group column and the value column, separated by one space."
    # "The rest of stdin is CSV text:"
    # "The first record is the header."
    
    # So the first LINE is G V (space-separated), and the REST is CSV.
    # The CSV itself has its own first record which is the header.
    
    # Let me re-parse. The first line of stdin is special.
    
    # Let me restart parsing more carefully.
    
    # Read all data
    data = sys.stdin.read()
    
    # Find the first newline to get the first line
    first_nl = data.find('\n')
    if first_nl == -1:
        # No newline at all - just one line?
        first_line = data
        rest = ""
    else:
        first_line = data[:first_nl]
        rest = data[first_nl + 1:]
    
    # Parse first line: should be "G V" separated by one space
    parts = first_line.split(' ')
    if len(parts) != 2:
        print("ERR")
        return
    
    G_name, V_name = parts[0], parts[1]
    
    if G_name == '' or V_name == '':
        print("ERR")
        return
    
    # Now parse the rest as CSV
    if rest == '':
        # No CSV data at all
        print("ERR")
        return
    
    # Parse CSV records from rest
    records = []
    current_field = []
    current_record = []
    in_quotes = False
    i = 0
    n = len(rest)
    
    while i < n:
        ch = rest[i]
        
        if in_quotes:
            if ch == '"':
                if i + 1 < n and rest[i + 1] == '"':
                    current_field.append('"')
                    i += 2
                else:
                    in_quotes = False
                    i += 1
            else:
                current_field.append(ch)
                i += 1
        else:
            if ch == '"':
                if len(current_field) == 0:
                    in_quotes = True
                    i += 1
                else:
                    print("ERR")
                    return
            elif ch == ',':
                current_record.append(''.join(current_field))
                current_field = []
                i += 1
            elif ch == '\n':
                current_record.append(''.join(current_field))
                current_field = []
                records.append(current_record)
                current_record = []
                i += 1
            else:
                current_field.append(ch)
                i += 1
    
    if current_field or current_record:
        current_record.append(''.join(current_field))
        records.append(current_record)
    
    # Filter empty records
    filtered_records = []
    for rec in records:
        if len(rec) == 1 and rec[0] == '':
            continue
        filtered_records.append(rec)
    
    if len(filtered_records) == 0:
        print("ERR")
        return
    
    # First record is header
    header = filtered_records[0]
    
    # Check distinctness
    if len(set(header)) != len(header):
        print("ERR")
        return
    
    # Check G and V are in header
    try:
        g_idx = header.index(G_name)
        v_idx = header.index(V_name)
    except ValueError:
        print("ERR")
        return
    
    num_cols = len(header)
    
    # Process data records
    sums = {}
    
    for rec in filtered_records[1:]:
        if len(rec) != num_cols:
            print("ERR")
            return
        
        val_str = rec[v_idx]
        if not is_valid_integer(val_str):
            print("ERR")
            return
        
        val = int(val_str)
        group_val = rec[g_idx]
        
        if group_val in sums:
            sums[group_val] += val
        else:
            sums[group_val] = val
    
    if not sums:
        # No data records (only header)
        pass
    
    # Sort by group value in ascending byte order
    sorted_groups = sorted(sums.keys(), key=lambda x: x.encode('utf-8'))
    
    for g in sorted_groups:
        print(f"{g}\t{sums[g]}")


if __name__ == '__main__':
    main()
