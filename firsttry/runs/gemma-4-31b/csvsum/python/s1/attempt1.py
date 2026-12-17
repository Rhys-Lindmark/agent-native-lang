import sys
import csv
import io

def solve():
    # Read the first line to get G and V
    line1 = sys.stdin.readline()
    if not line1:
        return
    
    header_config = line1.strip().split(' ')
    if len(header_config) != 2:
        print("ERR")
        return
    G_name, V_name = header_config

    # We use the csv module to handle quoting, escaped quotes, and multi-line fields.
    # However, we need to be careful about the "invalid" rules specified.
    # The csv module is generally compliant with the rules described.
    
    # Read the rest of the input
    input_data = sys.stdin.read()
    if not input_data:
        return

    # Using io.StringIO to treat the string as a file for the csv reader
    f = io.StringIO(input_data)
    reader = csv.reader(f, quotechar='"', delimiter=',', quoting=csv.QUOTE_MINIMAL, escapechar=None)

    try:
        # Skip empty lines at the start or between records
        def get_next_record():
            for row in reader:
                if not row or (len(row) == 1 and row[0] == ''):
                    continue
                return row
            return None

        header = get_next_record()
        if header is None:
            return

        # Header names must be distinct and include G and V
        if len(set(header)) != len(header) or G_name not in header or V_name not in header:
            print("ERR")
            return

        g_idx = header.index(G_name)
        v_idx = header.index(V_name)
        num_cols = len(header)

        sums = {}
        has_data = False

        while True:
            row = get_next_record()
            if row is None:
                break
            
            has_data = True
            # Every record must have as many fields as the header
            if len(row) != num_cols:
                print("ERR")
                return
            
            g_val = row[g_idx]
            v_str = row[v_idx]
            
            # V field must be an integer (optional -, then digits)
            # We check this manually to ensure it's strictly an integer without whitespace
            try:
                # int() allows leading/trailing whitespace, but the task implies strictness
                # "optional -, then digits"
                if not v_str:
                    raise ValueError
                if v_str[0] == '-':
                    if len(v_str) == 1 or not v_str[1:].isdigit():
                        raise ValueError
                elif not v_str.isdigit():
                    raise ValueError
                
                v_val = int(v_str)
            except ValueError:
                print("ERR")
                return

            sums[g_val] = sums.get(g_val, 0) + v_val

        if not has_data:
            return

        # Order lines by group value in ascending byte order
        # In Python 3, sorted() on strings uses Unicode code points, 
        # which matches byte order for standard ASCII/UTF-8 characters.
        for g in sorted(sums.keys()):
            print(f"{g}\t{sums[g]}")

    except csv.Error:
        print("ERR")
        return
    except Exception:
        print("ERR")
        return

if __name__ == "__main__":
    solve()

