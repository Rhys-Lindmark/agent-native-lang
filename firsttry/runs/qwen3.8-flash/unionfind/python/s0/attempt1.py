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
    
    # Union-Find with path compression and union by size
    parent = list(range(N + 1))  # 1-indexed, index 0 unused
    size = [1] * (N + 1)         # size of each group
    groups = N                     # number of groups
    
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]  # path halving
            x = parent[x]
        return x
    
    def union(a, b):
        nonlocal groups
        ra = find(a)
        rb = find(b)
        if ra == rb:
            return
        # Union by size
        if size[ra] < size[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        size[ra] += size[rb]
        groups -= 1
    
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
            except:
                output_lines.append("ERR")
                continue
            
            if not (1 <= a <= N and 1 <= b <= N):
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
            except:
                output_lines.append("ERR")
                continue
            
            if not (1 <= a <= N and 1 <= b <= N):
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
            except:
                output_lines.append("ERR")
                continue
            
            if not (1 <= a <= N):
                output_lines.append("ERR")
                continue
            
            root = find(a)
            output_lines.append(str(size[root]))
        
        elif cmd == 'C':
            output_lines.append(str(groups))
        
        else:
            # Unknown command? Not specified, but let's just skip or ERR
            pass
    
    print('\n'.join(output_lines))

if __name__ == '__main__':
    main()
