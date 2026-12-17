import sys


class DSU:
    def __init__(self, n):
        self.parent = list(range(n + 1))
        self.size = [1] * (n + 1)
        self.groups = n
        self.n = n

    def find(self, x):
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        self.groups -= 1

    def same(self, a, b):
        return self.find(a) == self.find(b)

    def group_size(self, a):
        return self.size[self.find(a)]

    def group_count(self):
        return self.groups


def valid(x, n):
    return 1 <= x <= n


def process(n, lines):
    dsu = DSU(n)
    out = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        cmd = parts[0]
        if cmd == 'U':
            a, b = int(parts[1]), int(parts[2])
            if not (valid(a, n) and valid(b, n)):
                out.append("ERR")
            else:
                dsu.union(a, b)
        elif cmd == 'Q':
            a, b = int(parts[1]), int(parts[2])
            if not (valid(a, n) and valid(b, n)):
                out.append("ERR")
            else:
                out.append("YES" if dsu.same(a, b) else "NO")
        elif cmd == 'S':
            a = int(parts[1])
            if not valid(a, n):
                out.append("ERR")
            else:
                out.append(str(dsu.group_size(a)))
        elif cmd == 'C':
            out.append(str(dsu.group_count()))
    return out


def selftest():
    # basic example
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
    assert process(1, ["C"]) == ["1"]
    assert process(1, ["S 1"]) == ["1"]
    assert process(1, ["Q 1 1"]) == ["YES"]
    assert process(1, ["U 1 1"]) == []
    assert process(1, ["C"]) == ["1"]

    # invalid operands
    assert process(3, ["Q 0 1"]) == ["ERR"]
    assert process(3, ["Q 1 4"]) == ["ERR"]
    assert process(3, ["S 0"]) == ["ERR"]
    assert process(3, ["S 4"]) == ["ERR"]
    assert process(3, ["U 0 1"]) == ["ERR"]
    assert process(3, ["U 1 4"]) == ["ERR"]
    # U with bad operand joins nothing
    assert process(3, ["U 1 4", "Q 1 2", "C"]) == ["ERR", "NO", "3"]

    # union idempotent
    assert process(3, ["U 1 2", "U 1 2", "C"]) == ["2"]

    # transitive connectivity
    assert process(4, ["U 1 2", "U 2 3", "Q 1 3", "Q 1 4", "C"]) == ["YES", "NO", "2"]

    # group size after merges
    assert process(5, ["U 1 2", "U 3 4", "U 2 3", "S 1", "S 4", "S 5", "C"]) == ["4", "4", "1", "2"]

    # empty lines ignored
    assert process(2, ["", "C", "", "S 1"]) == ["1", "1"]

    # self-union
    assert process(2, ["U 1 1", "C", "S 1"]) == ["2", "1"]

    # large-ish chain
    n = 1000
    lines = []
    for i in range(1, n):
        lines.append(f"U {i} {i+1}")
    lines.append("C")
    lines.append(f"S 1")
    lines.append(f"Q 1 {n}")
    res = process(n, lines)
    assert res == ["1", str(n), "YES"]


def main():
    data = sys.stdin.read().splitlines()
    if not data:
        return
    # find first non-empty line for N
    idx = 0
    while idx < len(data) and not data[idx].strip():
        idx += 1
    if idx >= len(data):
        return
    n = int(data[idx].split()[0])
    rest = data[idx + 1:]
    out = process(n, rest)
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
