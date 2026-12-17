import sys
import csv
from collections import defaultdict

def parse_csv_line(line):
    fields = []
    current_field = []
    in_quotes = False
    i = 0
    n = len(line)

    while i < n:
        char = line[i]
        if in_quotes:
            if char == '"':
                if i + 1 < n and line[i + 1] == '"':
                    current_field.append('"')
                    i += 2
                else:
                    in_quotes = False
                    i += 1
            else:
                current_field.append(char)
                i += 1
        else:
            if char == '"':
                in_quotes = True
                i += 1
            elif char == ',':
                fields.append(''.join(current_field))
                current_field = []
                i += 1
            else:
                current_field.append(char)
                i += 1

    fields.append(''.join(current_field))

    # Handle empty line (single empty field)
    if len(fields) == 1 and fields[0] == '':
        return None

    return fields

def main():
    data = sys.stdin.read()
    if not data:
        return

    lines = data.split('\n')
    if not lines:
        return

    # Parse first line "G V"
    header_line = lines[0].strip()
    if not header_line:
        print("ERR")
        return

    parts = header_line.split()
    if len(parts) != 2:
        print("ERR")
        return

    group_col_name, value_col_name = parts

    # Parse rest of the lines
    records = []
    for line in lines[1:]:
        if line == '':
            continue
        fields = parse_csv_line(line)
        if fields is None:
            continue
        records.append(fields)

    if not records:
        return

    # Validate header
    if len(records) == 0:
        return

    header = records[0]
    if len(header) != len(set(header)):
        print("ERR")
        return

    if group_col_name not in header or value_col_name not in header:
        print("ERR")
        return

    # Build mapping from column name to index
    try:
        group_idx = header.index(group_col_name)
        value_idx = header.index(value_col_name)
    except ValueError:
        print("ERR")
        return

    # Process data rows
    sums = defaultdict(int)
    for record in records[1:]:
        if len(record) != len(header):
            print("ERR")
            return

        group_val = record[group_idx]
        value_str = record[value_idx]

        # Validate value is an integer
        if not value_str.lstrip('-').isdigit():
            print("ERR")
            return

        try:
            value = int(value_str)
        except ValueError:
            print("ERR")
            return

        sums[group_val] += value

    # Output results sorted by group value in ascending byte order
    for group in sorted(sums.keys()):
        print(f"{group}\t{sums[group]}")

if __name__ == '__main__':
    try:
        main()
    except Exception:
        print("ERR")
        sys.exit(0)
