import sys

def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    idx = 0
    n = int(data[idx]); idx += 1

    parent = list(range(n + 1))
    size = [1] * (n + 1)
    # 0 unused, 1..n valid
    groups = n

    def find(x):
        root = x
        while parent[root] != root:
            root = parent[root]
        while parent[x] != root:
            parent[x], x = root, parent[x]
        return root

    out = []
    m = len(data)
    while idx < m:
        cmd = data[idx]; idx += 1
        if cmd == b'C':
            out.append(str(groups))
        elif cmd == b'S':
            a = int(data[idx]); idx += 1
            if a < 1 or a > n:
                out.append("ERR")
            else:
                out.append(str(size[find(a)]))
        elif cmd == b'U':
            a = int(data[idx]); idx += 1
            b = int(data[idx]); idx += 1
            if a < 1 or a > n or b < 1 or b > n:
                out.append("ERR")
            else:
                ra = find(a)
                rb = find(b)
                if ra != rb:
                    if size[ra] < size[rb]:
                        ra, rb = rb, ra
                    parent[rb] = ra
                    size[ra] += size[rb]
                    groups -= 1
        elif cmd == b'Q':
            a = int(data[idx]); idx += 1
            b = int(data[idx]); idx += 1
            if a < 1 or a > n or b < 1 or b > n:
                out.append("ERR")
            else:
                out.append("YES" if find(a) == find(b) else "NO")
        else:
            # Unknown command: skip (shouldn't happen)
            pass

    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")

main()
