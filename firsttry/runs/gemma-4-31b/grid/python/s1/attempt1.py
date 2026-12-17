import sys
from collections import deque

def solve():
    # Read the first line for dimensions
    line = sys.stdin.readline()
    if not line:
        return
    
    try:
        parts = line.split()
        if len(parts) != 2:
            print("ERR")
            return
        R = int(parts[0])
        C = int(parts[1])
    except ValueError:
        print("ERR")
        return

    grid = []
    for _ in range(R):
        row_line = sys.stdin.readline()
        # Remove only the trailing newline character if it exists
        if row_line.endswith('\n'):
            row_line = row_line[:-1]
        elif row_line.endswith('\r\n'):
            row_line = row_line[:-2]
            
        # Check if row is missing or length is incorrect
        if row_line == "" and R > 0 and _ == R-1:
            # This handles cases where the last line is completely empty/missing
            # but the problem says "the last line may lack its newline"
            # We must check if it actually failed to provide the string
            pass 
        
        if len(row_line) != C:
            print("ERR")
            return
        
        # Check for invalid characters
        for char in row_line:
            if char not in '.#SE':
                print("ERR")
                return
        grid.append(row_line)

    # Validate S and E counts
    start_pos = None
    end_pos = None
    s_count = 0
    e_count = 0

    for r in range(R):
        for c in range(C):
            if grid[r][c] == 'S':
                s_count += 1
                start_pos = (r, c)
            elif grid[r][c] == 'E':
                e_count += 1
                end_pos = (r, c)
    
    if s_count != 1 or e_count != 1:
        print("ERR")
        return

    # BFS for shortest path
    queue = deque([(start_pos[0], start_pos[1], 0)])
    visited = set([start_pos])
    
    while queue:
        r, c, dist = queue.popleft()
        
        if (r, c) == end_pos:
            print(dist)
            return
        
        for dr, dc in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C:
                if grid[nr][nc] != '#' and (nr, nc) not in visited:
                    visited.add((nr, nc))
                    queue.append((nr, nc, dist + 1))
                    
    print("-1")

if __name__ == "__main__":
    solve()
