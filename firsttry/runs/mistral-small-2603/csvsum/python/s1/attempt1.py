import sys
import csv

def read_csv(input_lines):
    if not input_lines:
        yield [], []
        return

    first_line = input_lines[0].rstrip('\n')
    parts = first_line.split(' ', 1)
    if len(parts) != 2:
        raise ValueError("Invalid header format")
    group_col, value_col = parts

    header = None
    rows = []

    for line in input_lines[1:]:
        if line == '\n':
            continue
        line = line.rstrip('\n')

        # Simple CSV parsing respecting quotes
        fields = []
        i = 0
        n = len(line)
        while i < n:
            if line[i] == '"':
                i += 1
                field = []
                while i < n:
                    if line[i] == '"':
                        i += 1
                        if i < n and line[i] == '"':
                            field.append('"')
                            i += 1
                        else:
                            break
                    else:
                        field.append(line[i])
                        i += 1
                fields.append(''.join(field))
                if i < n and line[i] != ',':
                    if line[i] != '\n' and line[i] != '':
                        raise ValueError("Invalid CSV format")
            elif line[i] == ',':
                fields.append('')
                i += 1
            else:
                field = []
                while i < n and line[i] not in [',', '\n']:
                    field.append(line[i])
                    i += 1
                fields.append(''.join(field))
                if i < n and line[i] == ',':
                    i += 1

        if not fields:
            continue

        if header is None:
            header = fields
            if group_col not in header or value_col not in header:
                raise ValueError("Header missing group or value column")
            if len(header) != len(set(header)):
                raise ValueError("Duplicate header names")
            group_index = header.index(group_col)
            value_index = header.index(value_col)
            continue

        if len(fields) != len(header):
            raise ValueError("Record field count mismatch")

        try:
            value = int(fields[value_index])
        except ValueError:
            raise ValueError("Invalid integer in value column")

        rows.append((fields[group_index], value))

    return header, rows

def main():
    input_lines = sys.stdin.read().splitlines()
    if not input_lines:
        print("ERR")
        return

    try:
        header, rows = read_csv(input_lines)
    except Exception:
        print("ERR")
        return

    if not rows:
        return

    group_sums = {}
    for group, value in rows:
        group_sums[group] = group_sums.get(group, 0) + value

    for group in sorted(group_sums.keys()):
        print(f"{group}\t{group_sums[group]}")

if __name__ == "__main__":
    main()
