import sys
from collections import deque

def solve():
    # Read all input lines
    input_data = sys.stdin.read().splitlines()
    if not input_data:
        return

    # First line contains R and C
    first_line = input_data[0].split()
    if len(first_line) != 2:
        # Technically the prompt says this line is always well-formed
        print("ERR")
        return
    
    try:
        R = int(first_line[0])
        C = int(first_line[1])
    except ValueError:
        print("ERR")
        return

    # Validate we have at least R lines of grid
    if len(input_data) < R + 1:
        print("ERR")
        return

    grid = []
    s_pos = None
    e_pos = None
    s_count = 0
    e_count = 0

    # Process R rows
    for i in range(1, R + 1):
        row = input_data[i]
        # Check length
        if len(row) != C:
            print("ERR")
            return
        
        # Check for invalid characters and count S/E
        for j, char in enumerate(row):
            if char not in '.#SE':
                print("ERR")
                return
            if char == 'S':
                s_count += 1
                s_pos = (i - 1, j)
            elif char == 'E':
                e_count += 1
                e_pos = (i - 1, j)
        grid.append(row)

    # Grid must have exactly one S and one E
    if s_count != 1 or e_count != 1:
        print("ERR")
        return

    # BFS for shortest path
    queue = deque([(s_pos[0], s_pos[1], 0)])
    visited = set([s_pos])
    
    while queue:
        r, c, dist = queue.popleft()
        
        if (r, c) == e_pos:
            print(dist)
            return
        
        # Check 4 neighbors
        for dr, dc in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C:
                if grid[nr][nc] != '#' and (nr, nc) not in visited:
                    visited.add((nr, nc))
                    queue.append((nr, nc, dist + 1))
    
    # E is unreachable
    print("-1")

if __name__ == "__main__":
    solve()
