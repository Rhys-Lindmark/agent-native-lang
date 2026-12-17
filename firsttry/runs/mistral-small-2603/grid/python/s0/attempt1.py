import sys
from collections import deque

def main():
    data = sys.stdin.read().splitlines()
    if not data:
        print("ERR")
        return

    try:
        R, C = map(int, data[0].split())
    except Exception:
        print("ERR")
        return

    if R < 1 or R > 300 or C < 1 or C > 300:
        print("ERR")
        return

    grid = []
    for i in range(1, R + 1):
        if i >= len(data):
            print("ERR")
            return
        row = data[i].rstrip('\n')
        if len(row) != C:
            print("ERR")
            return
        grid.append(row)

    start = None
    end = None
    for i in range(R):
        for j in range(C):
            if grid[i][j] == 'S':
                if start is not None:
                    print("ERR")
                    return
                start = (i, j)
            elif grid[i][j] == 'E':
                if end is not None:
                    print("ERR")
                    return
                end = (i, j)

    if start is None or end is None:
        print("ERR")
        return

    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    visited = [[False] * C for _ in range(R)]
    queue = deque()
    queue.append((start[0], start[1], 0))
    visited[start[0]][start[1]] = True

    while queue:
        x, y, dist = queue.popleft()
        if (x, y) == end:
            print(dist)
            return
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 0 <= nx < R and 0 <= ny < C:
                if not visited[nx][ny] and grid[nx][ny] != '#':
                    visited[nx][ny] = True
                    queue.append((nx, ny, dist + 1))

    print(-1)

if __name__ == "__main__":
    main()
