import sys

class DSU:
    def __init__(self, n):
        self.n = n
        self.parent = list(range(n + 1))
        self.size = [1] * (n + 1)
        self.groups = n

    def find(self, x):
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a, b):
        ra = self.find(a)
        rb = self.find(b)
        if ra == rb:
            return
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        self.groups -= 1

    def query(self, a, b):
        return self.find(a) == self.find(b)

    def group_size(self, a):
        return self.size[self.find(a)]

    def count_groups(self):
        return self.groups


def selftest():
    d = DSU(4)
    assert d.count_groups() == 4
    assert d.group_size(1) == 1
    assert not d.query(1, 2)
    d.union(1, 2)
    assert d.query(1, 2)
    assert not d.query(1, 3)
    assert d.group_size(2) == 2
    assert d.count_groups() == 3
    d.union(2, 1)
    assert d.count_groups() == 3
    d.union(3, 4)
    assert d.count_groups() == 2
    assert d.group_size(4) == 2
    d.union(1, 4)
    assert d.count_groups() == 1
    assert d.group_size(3) == 4
    assert d.query(1, 4)
    assert d.query(2, 3)

    d2 = DSU(1)
    assert d2.count_groups() == 1
    assert d2.group_size(1) == 1
    assert d2.query(1, 1)
    d2.union(1, 1)
    assert d2.count_groups() == 1

    d3 = DSU(5)
    d3.union(1, 2)
    d3.union(3, 4)
    d3.union(2, 3)
    assert d3.group_size(1) == 4
    assert d3.group_size(4) == 4
    assert d3.group_size(5) == 1
    assert d3.count_groups() == 2
    assert d3.query(1, 4)
    assert not d3.query(1, 5)

    # Simulate the example
    d4 = DSU(4)
    out = []
    d4.union(1, 2)
    out.append("YES" if d4.query(1, 2) else "NO")
    out.append("YES" if d4.query(1, 3) else "NO")
    # U 3 9 invalid -> ERR, no join
    out.append("ERR")
    out.append(str(d4.group_size(2)))
    out.append(str(d4.count_groups()))
    assert out == ["YES", "NO", "ERR", "2", "3"]


def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    idx = 0
    n = int(data[idx])
    idx += 1
    dsu = DSU(n)
    out = []

    while idx < len(data):
        cmd = data[idx]
        idx += 1
        if cmd == b'U':
            a = int(data[idx]); b = int(data[idx + 1])
            idx += 2
            if 1 <= a <= n and 1 <= b <= n:
                dsu.union(a, b)
            else:
                out.append("ERR")
        elif cmd == b'Q':
            a = int(data[idx]); b = int(data[idx + 1])
            idx += 2
            if 1 <= a <= n and 1 <= b <= n:
                out.append("YES" if dsu.query(a, b) else "NO")
            else:
                out.append("ERR")
        elif cmd == b'S':
            a = int(data[idx])
            idx += 1
            if 1 <= a <= n:
                out.append(str(dsu.group_size(a)))
            else:
                out.append("ERR")
        elif cmd == b'C':
            out.append(str(dsu.count_groups()))

    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    selftest()
    main()
