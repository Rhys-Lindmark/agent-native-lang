import sys
from collections import deque


def main():
    data = sys.stdin.buffer.read().decode('utf-8', errors='replace')
    lines = data.split('\n')

    if not lines or lines[0] == '':
        print("ERR")
        return

    first = lines[0].strip('\r')
    parts = first.split(' ')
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

    # rows start at index 1
    grid = []
    for i in range(R):
        idx = i + 1
        if idx >= len(lines):
            print("ERR")
            return
        row = lines[idx]
        if row.endswith('\r'):
            row = row[:-1]
        grid.append(row)

    start = None
    end = None
    s_count = 0
    e_count = 0

    for r in range(R):
        row = grid[r]
        if len(row) != C:
            print("ERR")
            return
        for c, ch in enumerate(row):
            if ch == 'S':
                s_count += 1
                start = (r, c)
            elif ch == 'E':
                e_count += 1
                end = (r, c)
            elif ch == '.' or ch == '#':
                pass
            else:
                print("ERR")
                return

    if s_count != 1 or e_count != 1:
        print("ERR")
        return

    # BFS
    dist = [[-1] * C for _ in range(R)]
    sr, sc = start
    dist[sr][sc] = 0
    dq = deque([(sr, sc)])
    directions = ((-1, 0), (1, 0), (0, -1), (0, 1))

    while dq:
        r, c = dq.popleft()
        if (r, c) == end:
            break
        d = dist[r][c] + 1
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and dist[nr][nc] == -1 and grid[nr][nc] != '#':
                dist[nr][nc] = d
                dq.append((nr, nc))

    er, ec = end
    print(dist[er][ec])


if __name__ == "__main__":
    main()
