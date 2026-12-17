import sys

def solve():
    # Read all input lines from stdin
    input_data = sys.stdin.read().splitlines()
    if not input_data:
        return

    # First line is N
    try:
        line_idx = 0
        while line_idx < len(input_data) and not input_data[line_idx].strip():
            line_idx += 1
        if line_idx >= len(input_data):
            return
        
        n_str = input_data[line_idx].strip()
        if not n_str:
            return
        n = int(n_str)
        line_idx += 1
    except (ValueError, IndexError):
        return

    # DSU structures
    # parent[i] stores the parent of i. If parent[i] == i, it's the root.
    # size[i] stores the size of the component if i is the root.
    parent = list(range(n + 1))
    size = [1] * (n + 1)
    size[0] = 0 # Element 0 is not used
    num_groups = n

    def find(i):
        # Path compression
        root = i
        while parent[root] != root:
            root = parent[root]
        while parent[i] != root:
            next_node = parent[i]
            parent[i] = root
            i = next_node
        return root

    def union(i, j):
        nonlocal num_groups
        root_i = find(i)
        root_j = find(j)
        if root_i != root_j:
            # Union by size
            if size[root_i] < size[root_j]:
                root_i, root_j = root_j, root_i
            parent[root_j] = root_i
            size[root_i] += size[root_j]
            num_groups -= 1

    def is_valid(x):
        return 1 <= x <= n

    # Process commands
    for i in range(line_idx, len(input_data)):
        line = input_data[i].strip()
        if not line:
            continue
        
        parts = line.split()
        cmd = parts[0]
        
        if cmd == 'U':
            if len(parts) < 3:
                continue
            try:
                a, b = int(parts[1]), int(parts[2])
                if is_valid(a) and is_valid(b):
                    union(a, b)
                else:
                    sys.stdout.write("ERR\n")
            except ValueError:
                sys.stdout.write("ERR\n")
        
        elif cmd == 'Q':
            if len(parts) < 3:
                continue
            try:
                a, b = int(parts[1]), int(parts[2])
                if is_valid(a) and is_valid(b):
                    sys.stdout.write("YES\n" if find(a) == find(b) else "NO\n")
                else:
                    sys.stdout.write("ERR\n")
            except ValueError:
                sys.stdout.write("ERR\n")
                
        elif cmd == 'S':
            if len(parts) < 2:
                continue
            try:
                a = int(parts[1])
                if is_valid(a):
                    sys.stdout.write(str(size[find(a)]) + "\n")
                else:
                    sys.stdout.write("ERR\n")
            except ValueError:
                sys.stdout.write("ERR\n")
                
        elif cmd == 'C':
            sys.stdout.write(str(num_groups) + "\n")
        else:
            # Ignore unknown commands or handle as needed
            pass

if __name__ == "__main__":
    solve()
