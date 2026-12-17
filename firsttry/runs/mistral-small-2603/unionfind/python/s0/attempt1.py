import sys

def main():
    data = sys.stdin.read().splitlines()
    if not data:
        return

    n = int(data[0].strip())
    if n < 1 or n > 200000:
        return

    parent = list(range(n + 1))
    size = [1] * (n + 1)
    group_count = n

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    index = 1
    output_lines = []
    while index < len(data):
        line = data[index].strip()
        index += 1
        if not line:
            continue

        parts = line.split()
        cmd = parts[0]

        if cmd == 'U':
            if len(parts) != 3:
                output_lines.append("ERR")
                continue
            try:
                a = int(parts[1])
                b = int(parts[2])
            except ValueError:
                output_lines.append("ERR")
                continue

            if a < 1 or a > n or b < 1 or b > n:
                output_lines.append("ERR")
                continue

            root_a = find(a)
            root_b = find(b)
            if root_a != root_b:
                if size[root_a] < size[root_b]:
                    root_a, root_b = root_b, root_a
                parent[root_b] = root_a
                size[root_a] += size[root_b]
                group_count -= 1

        elif cmd == 'Q':
            if len(parts) != 3:
                output_lines.append("ERR")
                continue
            try:
                a = int(parts[1])
                b = int(parts[2])
            except ValueError:
                output_lines.append("ERR")
                continue

            if a < 1 or a > n or b < 1 or b > n:
                output_lines.append("ERR")
                continue

            root_a = find(a)
            root_b = find(b)
            output_lines.append("YES" if root_a == root_b else "NO")

        elif cmd == 'S':
            if len(parts) != 2:
                output_lines.append("ERR")
                continue
            try:
                a = int(parts[1])
            except ValueError:
                output_lines.append("ERR")
                continue

            if a < 1 or a > n:
                output_lines.append("ERR")
                continue

            root_a = find(a)
            output_lines.append(str(size[root_a]))

        elif cmd == 'C':
            if len(parts) != 1:
                output_lines.append("ERR")
                continue
            output_lines.append(str(group_count))

        else:
            output_lines.append("ERR")

    print("\n".join(output_lines))

if __name__ == "__main__":
    main()
