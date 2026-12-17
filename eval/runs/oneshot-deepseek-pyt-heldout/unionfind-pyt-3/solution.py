import sys


class DSU:
    def __init__(self, n: int) -> None:
        self.n = n
        self.parent = list(range(n + 1))
        self.size = [1] * (n + 1)
        self.components = n

    def find(self, x: int) -> int:
        parent = self.parent
        root = x
        while parent[root] != root:
            root = parent[root]
        while parent[x] != root:
            nxt = parent[x]
            parent[x] = root
            x = nxt
        return root

    def union(self, a: int, b: int) -> None:
        ra = self.find(a)
        rb = self.find(b)
        if ra == rb:
            return
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        self.components -= 1

    def same(self, a: int, b: int) -> bool:
        return self.find(a) == self.find(b)

    def group_size(self, a: int) -> int:
        return self.size[self.find(a)]


def valid(x: int, n: int) -> bool:
    return 1 <= x <= n


def process(n: int, lines) -> list[str]:
    dsu = DSU(n)
    out: list[str] = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        cmd = parts[0]
        if cmd == "U":
            a = int(parts[1])
            b = int(parts[2])
            if not (valid(a, n) and valid(b, n)):
                out.append("ERR")
            else:
                dsu.union(a, b)
        elif cmd == "Q":
            a = int(parts[1])
            b = int(parts[2])
            if not (valid(a, n) and valid(b, n)):
                out.append("ERR")
            else:
                out.append("YES" if dsu.same(a, b) else "NO")
        elif cmd == "S":
            a = int(parts[1])
            if not valid(a, n):
                out.append("ERR")
            else:
                out.append(str(dsu.group_size(a)))
        elif cmd == "C":
            out.append(str(dsu.components))
        else:
            out.append("ERR")
    return out


def selftest() -> None:
    # Basic union and query
    d = DSU(4)
    d.union(1, 2)
    assert d.same(1, 2)
    assert not d.same(1, 3)
    assert d.group_size(1) == 2
    assert d.components == 3

    # Union with self does not change component count
    d.union(1, 1)
    assert d.components == 3
    assert d.group_size(1) == 2

    # Union of already connected groups
    d.union(2, 1)
    assert d.components == 3

    # Union chain
    d.union(2, 3)
    assert d.same(1, 3)
    assert d.group_size(3) == 3
    assert d.components == 2

    # Example from statement
    lines = [
        "U 1 2",
        "Q 1 2",
        "Q 1 3",
        "U 3 9",
        "S 2",
        "C",
    ]
    assert process(4, lines) == ["YES", "NO", "ERR", "2", "3"]

    # Out-of-range operands (0 and N+1) for each command
    lines2 = [
        "U 0 1",
        "U 1 5",
        "Q 0 1",
        "Q 1 5",
        "S 0",
        "S 5",
        "C",
    ]
    assert process(4, lines2) == ["ERR", "ERR", "ERR", "ERR", "ERR", "ERR", "4"]

    # Bad U must not join; its ERR is printed
    lines3 = ["U 1 2", "U 1 5", "Q 1 2", "Q 1 3", "C"]
    assert process(4, lines3) == ["ERR", "YES", "NO", "3"]

    # N = 1 edge case
    lines4 = ["Q 1 1", "S 1", "C", "U 1 1", "Q 1 1", "C"]
    assert process(1, lines4) == ["YES", "1", "1", "YES", "1"]

    # Large-ish operands within 64-bit signed range but out of 1..N
    big = 9223372036854775807
    neg = -9223372036854775808
    lines5 = [f"Q {big} 1", f"S {neg}", "C"]
    assert process(2, lines5) == ["ERR", "ERR", "2"]

    # Blank lines ignored
    lines6 = ["U 1 2", "", "Q 1 2", "   ", "C"]
    assert process(2, lines6) == ["YES", "2"]


if __name__ == "__main__":
    data = sys.stdin.read().splitlines()
    if data:
        first = data[0].strip()
        if first:
            n = int(first)
            out = process(n, data[1:])
            sys.stdout.write("\n".join(out))
            if out:
                sys.stdout.write("\n")
