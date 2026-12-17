import sys
from collections import deque

def main():
    data = sys.stdin.read().split('\n')
    if not data:
        print("ERR")
        return
    first = data[0].strip()
    parts = first.split()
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

    # Need exactly R rows after the first line
    # data[1:] may include trailing empty string from final newline
    rows = data[1:]
    # Remove a single trailing empty string caused by final newline, if present
    if rows and rows[-1] == '':
        rows = rows[:-1]

    if len(rows) != R:
        print("ERR")
        return

    grid = []
    for r in rows:
        if len(r) != C:
            print("ERR")
            return
        for ch in r:
            if ch not in '.#SE':
                print("ERR")
                return
        grid.append(r)

    # Check exactly one S and one E
    s_count = 0
    e_count = 0
    start = None
    end = None
    for i in range(R):
        for j in range(C):
            if grid[i][j] == 'S':
                s_count += 1
                start = (i, j)
            elif grid[i][j] == 'E':
                e_count += 1
                end = (i, j)

    if s_count != 1 or e_count != 1:
        print("ERR")
        return

    # BFS
    dist = [[-1] * C for _ in range(R)]
    sr, sc = start
    er, ec = end
    dist[sr][sc] = 0
    q = deque()
    q.append((sr, sc))
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    while q:
        r, c = q.popleft()
        if (r, c) == (er, ec):
            break
        d = dist[r][c]
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C:
                if grid[nr][nc] != '#' and dist[nr][nc] == -1:
                    dist[nr][nc] = d + 1
                    q.append((nr, nc))

    print(dist[er][ec])

if __name__ == "__main__":
    main()
