import sys
from sys import stdin

class UnionFind:
    def __init__(self, n):
        self.parent = list(range(n + 1))
        self.size = [1] * (n + 1)
        self.count = n

    def find(self, a):
        # Path compression
        if self.parent[a] != a:
            self.parent[a] = self.find(self.parent[a])
        return self.parent[a]

    def union(self, a, b):
        a_root = self.find(a)
        b_root = self.find(b)
        if a_root == b_root:
            return
        if self.size[a_root] < self.size[b_root]:
            a_root, b_root = b_root, a_root
        self.parent[b_root] = a_root
        self.size[a_root] += self.size[b_root]
        self.count -= 1

def main():
    data = sys.stdin.read().splitlines()
    if not data:
        return

    n = int(data[0].strip())
    uf = UnionFind(n)

    out_lines = []
    for line in data[1:]:
        if not line.strip():
            continue
        parts = line.strip().split()
        cmd = parts[0]

        try:
            if cmd == 'U':
                a = int(parts[1])
                b = int(parts[2])
                if 1 <= a <= n and 1 <= b <= n:
                    uf.union(a, b)
                else:
                    out_lines.append("ERR")
            elif cmd == 'Q':
                a = int(parts[1])
                b = int(parts[2])
                if 1 <= a <= n and 1 <= b <= n:
                    if uf.find(a) == uf.find(b):
                        out_lines.append("YES")
                    else:
                        out_lines.append("NO")
                else:
                    out_lines.append("ERR")
            elif cmd == 'S':
                a = int(parts[1])
                if 1 <= a <= n:
                    root = uf.find(a)
                    out_lines.append(str(uf.size[root]))
                else:
                    out_lines.append("ERR")
            elif cmd == 'C':
                out_lines.append(str(uf.count))
            else:
                out_lines.append("ERR")
        except (ValueError, IndexError):
            out_lines.append("ERR")

    sys.stdout.write("\n".join(out_lines))

if __name__ == "__main__":
    main()
