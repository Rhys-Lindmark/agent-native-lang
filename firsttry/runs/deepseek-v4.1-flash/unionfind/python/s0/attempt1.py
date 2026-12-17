import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    if not data:
        return

    idx = 0
    n = int(data[idx]); idx += 1

    parent = list(range(n + 1))
    size = [1] * (n + 1)
    groups = n

    def find(x: int) -> int:
        root = x
        while parent[root] != root:
            root = parent[root]
        while parent[x] != x:
            nxt = parent[x]
            parent[x] = root
            x = nxt
        return root

    out = []
    m = len(data)

    while idx < m:
        cmd = data[idx]; idx += 1

        if cmd == b'U':
            a = int(data[idx]); b = int(data[idx + 1]); idx += 2
            if a < 1 or a > n or b < 1 or b > n:
                out.append("ERR")
                continue
            ra = find(a)
            rb = find(b)
            if ra != rb:
                if size[ra] < size[rb]:
                    ra, rb = rb, ra
                parent[rb] = ra
                size[ra] += size[rb]
                groups -= 1

        elif cmd == b'Q':
            a = int(data[idx]); b = int(data[idx + 1]); idx += 2
            if a < 1 or a > n or b < 1 or b > n:
                out.append("ERR")
                continue
            if find(a) == find(b):
                out.append("YES")
            else:
                out.append("NO")

        elif cmd == b'S':
            a = int(data[idx]); idx += 1
            if a < 1 or a > n:
                out.append("ERR")
                continue
            out.append(str(size[find(a)]))

        elif cmd == b'C':
            out.append(str(groups))

        else:
            out.append("ERR")

    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
