import sys
from collections import deque

def parse_and_solve(data: str) -> str:
    lines = data.split("\n")
    # First line always well-formed per task, but be defensive.
    first = lines[0].strip() if lines else ""
    parts = first.split()
    if len(parts) != 2:
        return "ERR"
    try:
        R = int(parts[0])
        C = int(parts[1])
    except ValueError:
        return "ERR"

    # Gather grid rows: next R lines after the first.
    grid = []
    for i in range(1, R + 1):
        if i >= len(lines):
            return "ERR"
        row = lines[i]
        # Remove trailing carriage return if present (Windows line endings).
        if row.endswith("\r"):
            row = row[:-1]
        grid.append(row)

    # Validate dimensions and characters.
    for row in grid:
        if len(row) != C:
            return "ERR"
        for ch in row:
            if ch not in ".#SE":
                return "ERR"

    # Exactly one S and one E.
    s_count = 0
    e_count = 0
    start = None
    end = None
    for r in range(R):
        for c in range(C):
            if grid[r][c] == 'S':
                s_count += 1
                start = (r, c)
            elif grid[r][c] == 'E':
                e_count += 1
                end = (r, c)
    if s_count != 1 or e_count != 1:
        return "ERR"

    # BFS
    dist = [[-1] * C for _ in range(R)]
    sr, sc = start
    er, ec = end
    dist[sr][sc] = 0
    q = deque([(sr, sc)])
    directions = ((1, 0), (-1, 0), (0, 1), (0, -1))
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
    return str(dist[er][ec])


def solve_grid(R, C, rows):
    """Helper for selftest: validates and solves given rows, returns result string."""
    lines = [f"{R} {C}"] + list(rows)
    return parse_and_solve("\n".join(lines))


def selftest():
    # Basic example
    assert solve_grid(3, 4, ["S..#", ".#..", "...E"]) == "5"
    # Unreachable
    assert solve_grid(2, 2, ["S#", "#E"]) == "-1"
    # Start equals adjacent end
    assert solve_grid(1, 2, ["SE"]) == "1"
    # Single cell impossible (needs both S and E)
    assert solve_grid(1, 1, ["S"]) == "ERR"
    # Missing rows
    assert solve_grid(3, 3, ["S..", "..."]) == "ERR"
    # Wrong row length
    assert solve_grid(2, 3, ["S..", ".."]) == "ERR"
    # Invalid character
    assert solve_grid(2, 3, ["S..", "..X"]) == "ERR"
    # Two starts
    assert solve_grid(2, 2, ["SS", ".."]) == "ERR"
    # Zero ends
    assert solve_grid(2, 2, ["S.", ".."]) == "ERR"
    # Two ends
    assert solve_grid(2, 2, ["SE", "E."]) == "ERR"
    # Walls block, need detour
    assert solve_grid(3, 3, ["S#.", ".#.", "..E"]) == "4"
    # All open line
    assert solve_grid(1, 5, ["S...E"]) == "4"
    # Extra content after R-th row is ignored
    assert parse_and_solve("2 2\nS.\n.E\ngarbage line\nmore") == "2"
    # Last line lacking newline
    assert parse_and_solve("2 2\nS.\n.E") == "2"
    # Empty / malformed first line defensively
    assert parse_and_solve("") == "ERR"


def main():
    data = sys.stdin.read()
    sys.stdout.write(parse_and_solve(data))


if __name__ == "__main__":
    main()
