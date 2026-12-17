import sys

def solve():
    # Use fast I/O
    input_data = sys.stdin.read().split()
    if not input_data:
        return
    
    # Read N from the first token
    try:
        N = int(input_data[0])
    except (ValueError, IndexError):
        return

    # Disjoint Set Union (DSU) structures
    # parent[i] stores the parent of i. If parent[i] == i, it's a root.
    # size[i] stores the size of the component if i is a root.
    parent = list(range(N + 1))
    size = [1] * (N + 1)
    # size[0] is unused; we track number of components starting from N
    num_components = N
    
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
        nonlocal num_components
        root_i = find(i)
        root_j = find(j)
        if root_i != root_j:
            # Union by size
            if size[root_i] < size[root_j]:
                root_i, root_j = root_j, root_i
            parent[root_j] = root_i
            size[root_i] += size[root_j]
            num_components -= 1

    idx = 1
    output = []
    
    while idx < len(input_data):
        cmd = input_data[idx]
        idx += 1
        
        if cmd == 'U':
            if idx + 1 < len(input_data):
                try:
                    a = int(input_data[idx])
                    b = int(input_data[idx+1])
                    idx += 2
                    if 1 <= a <= N and 1 <= b <= N:
                        union(a, b)
                    else:
                        output.append("ERR")
                except ValueError:
                    output.append("ERR")
                    idx += 2
            else:
                break
        elif cmd == 'Q':
            if idx + 1 < len(input_data):
                try:
                    a = int(input_data[idx])
                    b = int(input_data[idx+1])
                    idx += 2
                    if 1 <= a <= N and 1 <= b <= N:
                        output.append("YES" if find(a) == find(b) else "NO")
                    else:
                        output.append("ERR")
                except ValueError:
                    output.append("ERR")
                    idx += 2
            else:
                break
        elif cmd == 'S':
            if idx < len(input_data):
                try:
                    a = int(input_data[idx])
                    idx += 1
                    if 1 <= a <= N:
                        output.append(str(size[find(a)]))
                    else:
                        output.append("ERR")
                except ValueError:
                    output.append("ERR")
                    idx += 1
            else:
                break
        elif cmd == 'C':
            output.append(str(num_components))
        else:
            # In case of unexpected command tokens, just skip
            pass

    sys.stdout.write("\n".join(output) + "\n")

if __name__ == "__main__":
    solve()
