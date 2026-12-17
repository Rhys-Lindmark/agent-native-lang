import sys
import csv
from collections import defaultdict

def parse_csv(input_lines):
    if not input_lines:
        return None, [], []

    # Parse first line to get G and V
    first_line = input_lines[0].strip()
    parts = first_line.split()
    if len(parts) != 2:
        raise ValueError("Invalid header format")
    group_col, value_col = parts

    # The second line is the CSV header
    if len(input_lines) < 2:
        raise ValueError("Missing CSV header")
    header_line = input_lines[1].strip()
    header = next(csv.reader([header_line]))
    if group_col not in header or value_col not in header:
        raise ValueError("Header missing group or value column")
    if len(header) != len(set(header)):
        raise ValueError("Duplicate header names")

    group_index = header.index(group_col)
    value_index = header.index(value_col)

    # Parse data rows
    rows = []
    for line in input_lines[2:]:
        if not line.strip():
            continue
        try:
            fields = next(csv.reader([line]))
        except csv.Error:
            raise ValueError("Invalid CSV format")
        if len(fields) != len(header):
            raise ValueError("Record field count mismatch")
        try:
            value = int(fields[value_index])
        except ValueError:
            raise ValueError("Invalid integer in value column")
        rows.append((fields[group_index], value))

    return header, rows

def main():
    input_lines = [line.rstrip('\n') for line in sys.stdin]

    try:
        header, rows = parse_csv(input_lines)
    except Exception:
        print("ERR")
        return

    if not rows:
        return

    group_sums = defaultdict(int)
    for group, value in rows:
        group_sums[group] += value

    for group in sorted(group_sums.keys()):
        print(f"{group}\t{group_sums[group]}")

if __name__ == "__main__":
    main()
