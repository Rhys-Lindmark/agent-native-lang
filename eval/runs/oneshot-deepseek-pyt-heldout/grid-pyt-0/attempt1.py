import sys
from collections import deque


def solve(data):
    lines = data.split('\n')
    if not lines:
        return "ERR"
    first = lines[0]
    parts = first.split(' ')
    if len(parts) != 2:
        return "ERR"
    try:
        R = int(parts[0])
        C = int(parts[1])
    except ValueError:
        return "ERR"
    if R < 1 or C < 1:
        return "ERR"

    grid = []
    for i in range(R):
        idx = i + 1
        if idx >= len(lines):
            return "ERR"
        row = lines[idx]
        if len(row) != C:
            return "ERR"
        grid.append(row)

    s_count = 0
    e_count = 0
    sr = sc = er = ec = -1
    for r in range(R):
        for c in range(C):
            ch = grid[r][c]
            if ch not in '.#SE':
                return "ERR"
            if ch == 'S':
                s_count += 1
                sr, sc = r, c
            elif ch == 'E':
                e_count += 1
                er, ec = r, c
    if s_count != 1 or e_count != 1:
        return "ERR"

    dist = [[-1] * C for _ in range(R)]
    dist[sr][sc] = 0
    q = deque()
    q.append((sr, sc))
    dirs = ((-1, 0), (1, 0), (0, -1), (0, 1))
    while q:
        r, c = q.popleft()
        if r == er and c == ec:
            return str(dist[r][c])
        d = dist[r][c]
        for dr, dc in dirs:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and dist[nr][nc] == -1:
                if grid[nr][nc] != '#':
                    dist[nr][nc] = d + 1
                    q.append((nr, nc))
    return "-1"


def selftest():
    # Example 1
    assert solve("3 4\nS..#\n.#..\n...E") == "5"
    # Example 2
    assert solve("2 2\nS#\n#E") == "-1"
    # Basic reachable
    assert solve("1 2\nSE") == "1"
    # Same cell impossible (needs exactly one S and one E, so not same)
    # Wall blocking
    assert solve("3 3\nS#E\n###\n...") == "-1"
    # Missing row
    assert solve("3 3\nS..\n...") == "ERR"
    # Wrong length row
    assert solve("2 3\nS..\n..") == "ERR"
    # Invalid character
    assert solve("1 3\nSXE") == "ERR"
    # No S
    assert solve("1 2\n.E") == "ERR"
    # No E
    assert solve("1 2\nS.") == "ERR"
    # Multiple S
    assert solve("1 3\nSSE") == "ERR"
    # Multiple E
    assert solve("1 3\nSEE") == "ERR"
    # Extra content after R rows ignored
    assert solve("1 2\nSE\ngarbage") == "1"
    # No trailing newline
    assert solve("1 2\nSE") == "1"
    # Open path with walls
    assert solve("4 4\nS.#.\n..#.\n..#.\n..E.") == "6"
    # Start adjacent to end
    assert solve("1 3\nS.E") == "2"
    # Single column
    assert solve("3 1\nS\n.\nE") == "2"
    # Single row
    assert solve("1 5\nS...E") == "4"
    # Start is end adjacent with wall detour
    assert solve("3 3\nS#.\n.#.\n..E") == "4"


def main():
    data = sys.stdin.read()
    sys.stdout.write(solve(data))


if __name__ == "__main__":
    main()
