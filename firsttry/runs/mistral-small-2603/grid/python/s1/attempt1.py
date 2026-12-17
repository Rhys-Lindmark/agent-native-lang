import sys
from collections import deque

def main():
    data = sys.stdin.read().splitlines()
    if not data:
        print("ERR")
        return

    # Parse first line
    try:
        R, C = map(int, data[0].split())
    except Exception:
        print("ERR")
        return

    if R < 1 or R > 300 or C < 1 or C > 300:
        print("ERR")
        return

    # Check we have enough lines
    if len(data) < R + 1:
        print("ERR")
        return

    grid = []
    start = None
    end = None

    for i in range(1, R + 1):
        row = data[i].rstrip('\n')
        if len(row) != C:
            print("ERR")
            return

        grid.append(row)
        for j, ch in enumerate(row):
            if ch == 'S':
                if start is not None:
                    print("ERR")
                    return
                start = (i - 1, j)
            elif ch == 'E':
                if end is not None:
                    print("ERR")
                    return
                end = (i - 1, j)

    if start is None or end is None:
        print("ERR")
        return

    # BFS
    visited = [[False] * C for _ in range(R)]
    queue = deque()
    queue.append((start[0], start[1], 0))
    visited[start[0]][start[1]] = True

    directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]

    while queue:
        x, y, dist = queue.popleft()

        if (x, y) == end:
            print(dist)
            return

        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 0 <= nx < R and 0 <= ny < C and not visited[nx][ny] and grid[nx][ny] != '#':
                visited[nx][ny] = True
                queue.append((nx, ny, dist + 1))

    print(-1)

if __name__ == "__main__":
    main()
