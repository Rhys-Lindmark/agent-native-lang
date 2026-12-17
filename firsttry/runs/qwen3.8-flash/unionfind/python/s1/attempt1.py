import sys

def main():
    data = sys.stdin.read().splitlines()
    if not data:
        return
    
    # First line is N
    try:
        N = int(data[0].strip())
    except:
        return
    
    # Initialize Union-Find structures
    parent = list(range(N + 1))  # 1-indexed, index 0 unused
    size = [1] * (N + 1)         # size of each group, initially 1 for each element
    groups_count = N              # number of connected components
    
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]  # path compression
            x = parent[x]
        return x
    
    def union(a, b):
        nonlocal groups_count
        ra = find(a)
        rb = find(b)
        if ra == rb:
            return
        # Union by size
        if size[ra] < size[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        size[ra] += size[rb]
        groups_count -= 1
    
    output_lines = []
    
    for i in range(1, len(data)):
        line = data[i].strip()
        if not line:
            continue
        
        tokens = line.split()
        cmd = tokens[0]
        
        if cmd == 'U':
            if len(tokens) < 3:
                output_lines.append("ERR")
                continue
            try:
                a = int(tokens[1])
                b = int(tokens[2])
            except ValueError:
                output_lines.append("ERR")
                continue
            
            # Check bounds
            if a < 1 or a > N or b < 1 or b > N:
                output_lines.append("ERR")
                continue
            
            union(a, b)
        
        elif cmd == 'Q':
            if len(tokens) < 3:
                output_lines.append("ERR")
                continue
            try:
                a = int(tokens[1])
                b = int(tokens[2])
            except ValueError:
                output_lines.append("ERR")
                continue
            
            if a < 1 or a > N or b < 1 or b > N:
                output_lines.append("ERR")
                continue
            
            if find(a) == find(b):
                output_lines.append("YES")
            else:
                output_lines.append("NO")
        
        elif cmd == 'S':
            if len(tokens) < 2:
                output_lines.append("ERR")
                continue
            try:
                a = int(tokens[1])
            except ValueError:
                output_lines.append("ERR")
                continue
            
            if a < 1 or a > N:
                output_lines.append("ERR")
                continue
            
            root = find(a)
            output_lines.append(str(size[root]))
        
        elif cmd == 'C':
            output_lines.append(str(groups_count))
        
        else:
            # Unknown command - treat as error? The problem says commands are U, Q, S, C.
            # But to be safe, we might print ERR for unknown commands.
            output_lines.append("ERR")
    
    sys.stdout.write('\n'.join(output_lines))
    if output_lines:
        sys.stdout.write('\n')

if __name__ == '__main__':
    main()
