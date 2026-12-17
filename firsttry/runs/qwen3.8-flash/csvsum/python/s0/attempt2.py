import sys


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


def parse_csv_records(data):
    """Parse CSV data into records. Each record is a list of fields (strings).
    
    Handles quoted fields with embedded commas and newlines.
    Returns (records, error) where error is True if invalid format detected.
    """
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
                # Check for escaped quote ""
                if i + 1 < n and data[i + 1] == '"':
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
                # A quote can only start a field at the beginning of a field
                if len(current_field) == 0:
                    in_quotes = True
                    i += 1
                else:
                    # " inside unquoted field is invalid
                    return None, True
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
    
    # Handle the last field/record if input doesn't end with newline
    if in_quotes:
        # Quote never closed
        return None, True
    
    if current_field or current_record:
        current_record.append(''.join(current_field))
        records.append(current_record)
    
    return records, False


def main():
    data = sys.stdin.read()
    
    # The first line is "G V" separated by one space
    # Find the first newline
    first_nl = data.find('\n')
    if first_nl == -1:
        # Entire input is just the first line, no CSV data
        print("ERR")
        return
    
    first_line = data[:first_nl]
    rest = data[first_nl + 1:]
    
    # Parse first line: should be exactly two parts separated by one space
    parts = first_line.split(' ')
    if len(parts) != 2:
        print("ERR")
        return
    
    G_name, V_name = parts[0], parts[1]
    
    if G_name == '' or V_name == '':
        print("ERR")
        return
    
    # If rest is empty, there's no CSV content
    if rest == '':
        print("ERR")
        return
    
    # Parse CSV records from rest
    records, err = parse_csv_records(rest)
    if err:
        print("ERR")
        return
    
    # Filter out empty records (single empty field from empty lines)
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
    
    # Check distinctness of header names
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
    has_data = False
    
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
        has_data = True
    
    if not has_data:
        # No data records, print nothing
        return
    
    # Sort by group value in ascending byte order
    sorted_groups = sorted(sums.keys(), key=lambda x: x.encode('utf-8'))
    
    for g in sorted_groups:
        print(f"{g}\t{sums[g]}")


if __name__ == '__main__':
    main()
