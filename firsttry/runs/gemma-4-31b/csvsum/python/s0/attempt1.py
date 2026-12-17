import sys
import csv
import io

def solve():
    # Read the first line to get G and V
    first_line = sys.stdin.readline()
    if not first_line:
        return
    
    line_parts = first_line.strip().split(' ')
    if len(line_parts) != 2:
        print("ERR")
        return
    
    group_col_name, val_col_name = line_parts

    # Use csv module to handle quoted fields and escaped quotes
    # We use a custom reader to strictly enforce the rules provided
    # since the standard csv module is quite permissive.
    try:
        # Read the remaining input
        input_data = sys.stdin.read()
        f = io.StringIO(input_data)
        
        # csv.reader with quoting=csv.QUOTE_MINIMAL handles the basic requirements
        # but we need to verify the specific constraints mentioned in the task.
        reader = csv.reader(f, quotechar='"', delimiter=',', quoting=csv.QUOTE_MINIMAL)
        
        # Get the header
        try:
            header = next(reader)
        except StopIteration:
            # No CSV content provided
            return

        # Header names must be distinct and include G and V
        if len(set(header)) != len(header):
            print("ERR")
            return
        if group_col_name not in header or val_col_name not in header:
            print("ERR")
            return

        g_idx = header.index(group_col_name)
        v_idx = header.index(val_col_name)
        
        sums = {}
        has_data = False

        for row in reader:
            # Skip empty lines (single empty field)
            if len(row) == 1 and row[0] == "":
                continue
            
            # Every record must have as many fields as the header
            if len(row) != len(header):
                print("ERR")
                return
            
            # Validate V field is an integer
            v_val_str = row[v_idx]
            try:
                # Python's int() accepts leading/trailing whitespace, 
                # but the task implies a strict numeric format.
                # We check if it's a valid integer representation.
                v_val = int(v_val_str)
                # Ensure no weird characters like '1.0' or ' 1' are passed
                # though int() handles basic whitespace. 
                # The prompt says: (optional '-', then digits)
                # Let's verify the string strictly.
                s = v_val_str
                if not s: raise ValueError()
                start = 1 if s[0] == '-' else 0
                if start == len(s) or not s[start:].isdigit():
                    raise ValueError()
            except ValueError:
                print("ERR")
                return
            
            g_val = row[g_idx]
            sums[g_val] = sums.get(g_val, 0) + v_val
            has_data = True

        if not has_data:
            return

        # Sort group values by ascending byte order (lexicographical)
        for group in sorted(sums.keys()):
            print(f"{group}\t{sums[group]}")

    except (csv.Error, EOFError):
        print("ERR")
        return
    except Exception:
        print("ERR")
        return

if __name__ == "__main__":
    solve()
