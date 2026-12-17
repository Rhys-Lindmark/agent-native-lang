import sys
from collections import deque


def parse_input(data: str):
    """
    Parse the input string.
    Returns (R, C, grid) on success.
    Returns None on any validation error.
    """
    # Split preserving only what we need. The first line is always well-formed.
    lines = data.splitlines()

    if len(lines) == 0:
        return None

    first = lines[0]
    parts = first.split(" ")
    if len(parts) != 2:
        return None
    try:
        R = int(parts[0])
        C = int(parts[1])
    except ValueError:
        return None

    # R,C constraints per spec (though spec says first line always well-formed)
    if not (1 <= R <= 300 and 1 <= C <= 300):
        return None

    # Need exactly R rows after the first line.
    # lines[1:] must have at least R entries.
    if len(lines) - 1 < R:
        return None

    grid = []
    for i in range(R):
        row = lines[1 + i]
        # Row length must be exactly C. Note: splitlines removes newline chars,
        # so trailing spaces would still be present. We require exact length C.
        if len(row) != C:
            return None
        for ch in row:
            if ch not in ".#SE":
                return None
        grid.append(row)

    # Exactly one S and one E
    s_count = 0
    e_count = 0
    for row in grid:
        s_count += row.count("S")
        e_count += row.count("E")
    if s_count != 1 or e_count != 1:
        return None

    return R, C, grid


def solve(R: int, C: int, grid) -> int:
    """
    Return shortest path length from S to E, or -1 if unreachable.
    Assumes valid grid (exactly one S and one E).
    """
    start = None
    end = None
    for r in range(R):
        for c in range(C):
            if grid[r][c] == 'S':
                start = (r, c)
            elif grid[r][c] == 'E':
                end = (r, c)

    # BFS
    dist = [[-1] * C for _ in range(R)]
    sr, sc = start
    er, ec = end
    dist[sr][sc] = 0
    q = deque([(sr, sc)])

    while q:
        r, c = q.popleft()
        if (r, c) == (er, ec):
            return dist[r][c]
        d = dist[r][c]
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C:
                if grid[nr][nc] != '#' and dist[nr][nc] == -1:
                    dist[nr][nc] = d + 1
                    q.append((nr, nc))

    return -1


def process(data: str) -> str:
    parsed = parse_input(data)
    if parsed is None:
        return "ERR"
    R, C, grid = parsed
    return str(solve(R, C, grid))


def selftest():
    # Rule: valid example 1 -> 5
    assert process("3 4\nS..#\n.#..\n...E\n") == "5"
    # Rule: unreachable example -> -1
    assert process("2 2\nS#\n#E\n") == "-1"
    # Edge: 1x2 grid S E -> 1
    assert process("1 2\nSE\n") == "1"
    # Edge: 1x1 grid cannot have both S and E -> ERR
    assert process("1 1\nS\n") == "ERR"
    # Rule: missing row -> ERR
    assert process("2 2\nS.\n") == "ERR"
    # Rule: row too short -> ERR
    assert process("2 2\nS.\n.E\n") == "ERR"
    # Rule: row too long -> ERR
    assert process("2 2\nS..\n.E\n") == "ERR"
    # Rule: invalid character -> ERR
    assert process("2 2\nSX\n#E\n") == "ERR"
    # Rule: no S -> ERR
    assert process("2 2\n..\n.E\n") == "ERR"
    # Rule: no E -> ERR
    assert process("2 2\nS.\n..\n") == "ERR"
    # Rule: two S -> ERR
    assert process("2 2\nSS\n.E\n") == "ERR"
    # Rule: two E -> ERR
    assert process("2 2\nS.\nEE\n") == "ERR"
    # Rule: last line may lack newline -> still fine
    assert process("1 2\nSE") == "1"
    # Rule: ignore anything after the R-th row
    assert process("2 2\nS.\n.E\ngarbage\nmore\n") == "2"
    # Edge: start adjacent to end in bigger grid
    assert process("3 3\nS..\n.#.\n..E\n") == "4"
    # Edge: path requires going around a wall
    assert process("3 3\nS#.\n.#.\n..E\n") == "4"
    # Edge: S and E adjacent
    assert process("1 3\nSE.\n") == "1"
    # Edge: fully open 3x3 -> 4
    assert process("3 3\nS..\n...\n..E\n") == "4"
    # Edge: S and E on same cell impossible by rules, but two markers check
    # Edge: spaces in row count as invalid char
    assert process("1 2\nS \n") == "ERR"
    # Edge: empty input -> ERR
    assert process("") == "ERR"
    # Edge: only first line -> ERR (missing rows)
    assert process("1 1\n") == "ERR"
    # Edge: 1x2 with wall in between is just 1x2 SE, already tested.
    # Edge: larger unreachable
    assert process("3 3\nS#E\n###\n...\n") == "-1"


def main():
    data = sys.stdin.read()
    result = process(data)
    sys.stdout.write(result + "\n")


if __name__ == "__main__":
    main()
