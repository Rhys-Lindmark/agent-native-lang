import sys
from collections import deque

def main():
    data = sys.stdin.read()
    if not data:
        print("ERR")
        return
    
    lines = data.splitlines()
    
    # First line must be R C
    if len(lines) < 1:
        print("ERR")
        return
    
    first_line = lines[0]
    parts = first_line.split()
    if len(parts) != 2:
        print("ERR")
        return
    
    try:
        R_str, C_str = parts
        R = int(R_str)
        C = int(C_str)
    except ValueError:
        print("ERR")
        return
    
    if not (1 <= R <= 300 and 1 <= C <= 300):
        print("ERR")
        return
    
    # We need exactly R rows after the first line
    if len(lines) < 1 + R:
        print("ERR")
        return
    
    grid = []
    for i in range(1, 1 + R):
        row = lines[i]
        if len(row) != C:
            print("ERR")
            return
        for ch in row:
            if ch not in ".#SE":
                print("ERR")
                return
        grid.append(row)
    
    # Find S and E positions
    start = None
    end = None
    s_count = 0
    e_count = 0
    
    for r in range(R):
        for c in range(C):
            if grid[r][c] == 'S':
                s_count += 1
                start = (r, c)
            elif grid[r][c] == 'E':
                e_count += 1
                end = (r, c)
    
    if s_count != 1 or e_count != 1:
        print("ERR")
        return
    
    # BFS to find shortest path
    sr, sc = start
    er, ec = end
    
    # If start is same as end (shouldn't happen since there's exactly one S and one E, but they could be different cells)
    if (sr, sc) == (er, ec):
        print(0)
        return
    
    visited = [[False] * C for _ in range(R)]
    queue = deque()
    queue.append((sr, sc, 0))
    visited[sr][sc] = True
    
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    
    while queue:
        r, c, dist = queue.popleft()
        
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C:
                if not visited[nr][nc]:
                    cell = grid[nr][nc]
                    if cell != '#':
                        if (nr, nc) == (er, ec):
                            print(dist + 1)
                            return
                        visited[nr][nc] = True
                        queue.append((nr, nc, dist + 1))
    
    print(-1)

if __name__ == "__main__":
    main()
