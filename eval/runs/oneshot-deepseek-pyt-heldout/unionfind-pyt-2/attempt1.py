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
        # path compression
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

    def query(self, a, b):
        return self.find(a) == self.find(b)

    def group_size(self, a):
        return self.size[self.find(a)]

    def group_count(self):
        return self.groups


def valid(x, n):
    return 1 <= x <= n


def process(n, commands):
    """Process a list of command strings, return list of output strings."""
    dsu = DSU(n)
    out = []
    for cmd in commands:
        cmd = cmd.strip()
        if not cmd:
            continue
        parts = cmd.split()
        op = parts[0]
        if op == 'U':
            a, b = int(parts[1]), int(parts[2])
            if not (valid(a, n) and valid(b, n)):
                out.append("ERR")
            else:
                dsu.union(a, b)
        elif op == 'Q':
            a, b = int(parts[1]), int(parts[2])
            if not (valid(a, n) and valid(b, n)):
                out.append("ERR")
            else:
                out.append("YES" if dsu.query(a, b) else "NO")
        elif op == 'S':
            a = int(parts[1])
            if not valid(a, n):
                out.append("ERR")
            else:
                out.append(str(dsu.group_size(a)))
        elif op == 'C':
            out.append(str(dsu.group_count()))
    return out


def selftest():
    # Rule: U joins groups, prints nothing
    d = DSU(4)
    d.union(1, 2)
    assert d.find(1) == d.find(2)
    # Q prints YES when same group, NO otherwise
    assert d.query(1, 2) is True
    assert d.query(1, 3) is False
    # S prints size of group
    assert d.group_size(1) == 2
    assert d.group_size(3) == 1
    # C prints number of groups
    assert d.group_count() == 3
    # Invalid operand: U with bad operand prints ERR and joins nothing
    d2 = DSU(4)
    out = process(4, ["U 3 9"])
    assert out == ["ERR"]
    assert d2.find(3) != d2.find(4)
    # Invalid operand for Q
    out = process(4, ["Q 1 0"])
    assert out == ["ERR"]
    # Invalid operand for S
    out = process(4, ["S 5"])
    assert out == ["ERR"]
    # Invalid operand for U with a bad and good operand
    out = process(4, ["U 0 1"])
    assert out == ["ERR"]
    # N = 1 edge case
    out = process(1, ["C", "S 1", "Q 1 1", "U 1 1", "C"])
    assert out == ["1", "1", "YES", "1"]
    # Example from task
    example_in = ["U 1 2", "Q 1 2", "Q 1 3", "U 3 9", "S 2", "C"]
    out = process(4, example_in)
    assert out == ["YES", "NO", "ERR", "2", "3"]
    # Union of already-united groups doesn't change count
    out = process(3, ["U 1 2", "U 1 2", "C"])
    assert out == ["2"]
    # Group size after multiple unions
    out = process(5, ["U 1 2", "U 2 3", "U 4 5", "S 1", "S 4", "C"])
    assert out == ["3", "2", "2"]
    # find path compression correctness
    d3 = DSU(10)
    for i in range(1, 10):
        d3.union(i, i + 1)
    assert d3.group_count() == 1
    assert d3.group_size(1) == 10
    assert d3.find(5) == d3.find(10)
    # Empty command lines are ignored
    out = process(2, ["", "C", ""])
    assert out == ["2"]
    # Large-ish union by size
    d4 = DSU(1000)
    for i in range(1, 1000):
        d4.union(i, i + 1)
    assert d4.group_count() == 1
    assert d4.group_size(500) == 1000


def main():
    data = sys.stdin.read().split('\n')
    if not data:
        return
    # first non-empty line is N
    idx = 0
    while idx < len(data) and data[idx].strip() == "":
        idx += 1
    if idx >= len(data):
        return
    n = int(data[idx].strip())
    idx += 1
    dsu = DSU(n)
    out = []
    for line in data[idx:]:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        op = parts[0]
        if op == 'U':
            a, b = int(parts[1]), int(parts[2])
            if not (valid(a, n) and valid(b, n)):
                out.append("ERR")
            else:
                dsu.union(a, b)
        elif op == 'Q':
            a, b = int(parts[1]), int(parts[2])
            if not (valid(a, n) and valid(b, n)):
                out.append("ERR")
            else:
                out.append("YES" if dsu.query(a, b) else "NO")
        elif op == 'S':
            a = int(parts[1])
            if not valid(a, n):
                out.append("ERR")
            else:
                out.append(str(dsu.group_size(a)))
        elif op == 'C':
            out.append(str(dsu.group_count()))
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    selftest()
    main()
