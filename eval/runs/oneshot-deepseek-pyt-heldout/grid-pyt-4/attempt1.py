import sys
from collections import deque


def parse_input(data: str):
    """Parse the whole input string. Returns (R, C, grid) or None on error."""
    lines = data.split('\n')
    if not lines:
        return None
    first = lines[0]
    parts = first.split(' ')
    if len(parts) != 2:
        return None
    try:
        R = int(parts[0])
        C = int(parts[1])
    except ValueError:
        return None
    if R < 1 or C < 1 or R > 300 or C > 300:
        return None
    rows = []
    # We need R rows after the first line. lines[1:] up to R lines.
    available = lines[1:]
    if len(available) < R:
        return None
    for i in range(R):
        row = available[i]
        if len(row) != C:
            return None
        for ch in row:
            if ch not in '.#SE':
                return None
        rows.append(row)
    # Count S and E
    s_count = sum(row.count('S') for row in rows)
    e_count = sum(row.count('E') for row in rows)
    if s_count != 1 or e_count != 1:
        return None
    return R, C, rows


def solve(R, C, grid):
    """Return shortest path length or -1."""
    sr = sc = er = ec = -1
    for r in range(R):
        for c in range(C):
            if grid[r][c] == 'S':
                sr, sc = r, c
            elif grid[r][c] == 'E':
                er, ec = r, c
    dist = [[-1] * C for _ in range(R)]
    dist[sr][sc] = 0
    dq = deque()
    dq.append((sr, sc))
    while dq:
        r, c = dq.popleft()
        if r == er and c == ec:
            return dist[r][c]
        d = dist[r][c] + 1
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C:
                if grid[nr][nc] != '#' and dist[nr][nc] == -1:
                    dist[nr][nc] = d
                    dq.append((nr, nc))
    return -1


def process(data: str) -> str:
    parsed = parse_input(data)
    if parsed is None:
        return "ERR"
    R, C, grid = parsed
    return str(solve(R, C, grid))


def selftest():
    # Example 1
    assert process("3 4\nS..#\n.#..\n...E\n") == "5"
    # Example 2
    assert process("2 2\nS#\n#E\n") == "-1"
    # No trailing newline on last line
    assert process("3 4\nS..#\n.#..\n...E") == "5"
    # Missing row
    assert process("3 4\nS..#\n.#..\n") == "ERR"
    # Wrong row length
    assert process("2 3\nS..\n..\n") == "ERR"
    # Invalid character
    assert process("2 2\nS.\n.X\n") == "ERR"
    # Two S
    assert process("2 2\nSS\n.E\n") == "ERR"
    # No E
    assert process("2 2\nS.\n..\n") == "ERR"
    # Extra content after R-th row ignored
    assert process("2 2\nS.\n.E\nextra\nmore") == "2"
    # Extra long last line beyond C is an error (length must be exactly C)
    assert process("2 2\nS.\n.EX\n") == "ERR"
    # Single cell can't have both S and E, so must be ERR
    assert process("1 1\nS\n") == "ERR"
    # Adjacent start and end
    assert process("1 2\nSE\n") == "1"
    # Reachable around wall
    assert process("3 3\nS.#\n..#\n..E\n") == "4"
    # Start equals end not possible; but check simple open
    assert process("1 3\nS.E\n") == "2"
    # Bad first line format
    assert process("2\nS.\n.E\n") == "ERR"
    # Non-integer first line
    assert process("a b\nS.\n.E\n") == "ERR"
    # Zero dimensions
    assert process("0 2\n") == "ERR"
    # Grid with walls only around, unreachable
    assert process("3 3\nS#E\n###\n...\n") == "-1"
    # Rows containing only valid chars but wrong count of E
    assert process("2 2\nS.\n.EE\n") == "ERR"


def main():
    data = sys.stdin.read()
    print(process(data))


if __name__ == "__main__":
    main()
