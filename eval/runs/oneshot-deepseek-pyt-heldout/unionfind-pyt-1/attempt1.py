import sys


class DSU:
    def __init__(self, n: int):
        self.parent = list(range(n + 1))
        self.size = [1] * (n + 1)
        self.components = n

    def find(self, x: int) -> int:
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        self.components -= 1

    def connected(self, a: int, b: int) -> bool:
        return self.find(a) == self.find(b)

    def group_size(self, a: int) -> int:
        return self.size[self.find(a)]


def process(n: int, lines) -> list:
    dsu = DSU(n)
    out = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        cmd = parts[0]
        if cmd == "U":
            a = int(parts[1])
            b = int(parts[2])
            if not (1 <= a <= n) or not (1 <= b <= n):
                out.append("ERR")
            else:
                dsu.union(a, b)
        elif cmd == "Q":
            a = int(parts[1])
            b = int(parts[2])
            if not (1 <= a <= n) or not (1 <= b <= n):
                out.append("ERR")
            else:
                out.append("YES" if dsu.connected(a, b) else "NO")
        elif cmd == "S":
            a = int(parts[1])
            if not (1 <= a <= n):
                out.append("ERR")
            else:
                out.append(str(dsu.group_size(a)))
        elif cmd == "C":
            out.append(str(dsu.components))
    return out


def selftest() -> None:
    # Basic example from the task
    lines = [
        "U 1 2",
        "Q 1 2",
        "Q 1 3",
        "U 3 9",
        "S 2",
        "C",
    ]
    assert process(4, lines) == ["YES", "NO", "ERR", "2", "3"]

    # N = 1
    assert process(1, ["C", "S 1", "Q 1 1"]) == ["1", "1", "YES"]

    # Out-of-range operands on each command type
    assert process(3, ["U 0 1", "U 1 4", "Q 0 1", "Q 1 4", "S 0", "S 4"]) == [
        "ERR", "ERR", "ERR", "ERR", "ERR", "ERR"
    ]

    # U with a bad operand joins nothing (component count unchanged)
    assert process(3, ["U 1 5", "C", "Q 1 2", "U 1 2", "C", "Q 1 2"]) == [
        "ERR", "3", "NO", "2", "YES"
    ]

    # Sizes after unions
    assert process(5, ["U 1 2", "U 2 3", "U 4 5", "S 1", "S 3", "S 4", "S 5", "C"]) == [
        "3", "3", "2", "2", "2"
    ]

    # Idempotent union
    assert process(3, ["U 1 2", "U 1 2", "C", "S 1"]) == ["2", "2"]

    # Self union
    assert process(3, ["U 1 1", "C", "S 1"]) == ["3", "1"]

    # Chain of unions
    assert process(6, ["U 1 2", "U 3 4", "U 5 6", "U 2 3", "U 4 5", "C", "S 1"]) == [
        "1", "6"
    ]

    # Empty lines are ignored
    assert process(2, ["", "U 1 2", "", "Q 1 2", ""]) == ["YES"]

    # Large N boundary (just constructing and querying)
    dsu = DSU(200000)
    assert dsu.components == 200000
    assert dsu.group_size(200000) == 1
    dsu.union(1, 200000)
    assert dsu.connected(1, 200000)
    assert dsu.components == 199999
    assert dsu.group_size(1) == 2


def main() -> None:
    data = sys.stdin.buffer.read().decode()
    lines = data.splitlines()
    if not lines:
        return
    n = int(lines[0].strip())
    out = process(n, lines[1:])
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    selftest()
    main()
