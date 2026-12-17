import sys
from collections import deque

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    
    # Parse first line for R and C
    if not lines:
        print("ERR")
        return
    
    first_line = lines[0]
    parts = first_line.strip().split()
    
    if len(parts) != 2:
        print("ERR")
        return
    
    try:
        R = int(parts[0])
        C = int(parts[1])
    except ValueError:
        print("ERR")
        return
    
    if R < 1 or C < 1 or R > 300 or C > 300:
        print("ERR")
        return
    
    # Check that we have at least R more lines after the first line
    # The grid rows are lines[1] through lines[R]
    if len(lines) < R + 1:
        print("ERR")
        return
    
    grid = []
    s_count = 0
    e_count = 0
    start_pos = None
    end_pos = None
    
    valid_chars = set('.#SE')
    
    for i in range(1, R + 1):
        row = lines[i]
        # Note: the problem says "each meant to be exactly C characters"
        # We need to check length. But careful: what about trailing newline issues?
        # Since we split by '\n', each line should be exact.
        # However, the last line may lack its newline - but we're reading all content and splitting.
        # If a row has length other than C, it's an error.
        
        if len(row) != C:
            print("ERR")
            return
        
        for ch in row:
            if ch not in valid_chars:
                print("ERR")
                return
            if ch == 'S':
                s_count += 1
                start_pos = (i - 1, len(grid))  # row index in grid, col index
            elif ch == 'E':
                e_count += 1
                end_pos = (i - 1, len(grid))
        
        grid.append(row)
    
    if s_count != 1 or e_count != 1:
        print("ERR")
        return
    
    if start_pos is None or end_pos is None:
        print("ERR")
        return
    
    # BFS from start_pos to end_pos
    sr, sc = start_pos
    er, ec = end_pos
    
    visited = [[False] * C for _ in range(R)]
    queue = deque()
    queue.append((sr, sc, 0))
    visited[sr][sc] = True
    
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    
    while queue:
        r, c, dist = queue.popleft()
        
        if (r, c) == (er, ec):
            print(dist)
            return
        
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C:
                if not visited[nr][nc]:
                    cell = grid[nr][nc]
                    if cell != '#':
                        visited[nr][nc] = True
                        queue.append((nr, nc, dist + 1))
    
    print(-1)

if __name__ == "__main__":
    main()
