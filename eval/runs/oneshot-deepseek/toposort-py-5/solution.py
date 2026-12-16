import sys
import heapq


def main():
    data = sys.stdin.read()
    lines = data.splitlines()

    deps = {}  # name -> set of dependencies
    all_names = set()

    for line in lines:
        line = line.strip()
        if not line:
            continue
        if ':' in line:
            name, rest = line.split(':', 1)
        else:
            name, rest = line, ''
        name = name.strip()
        if not name:
            continue
        all_names.add(name)
        dep_set = deps.setdefault(name, set())
        for tok in rest.split():
            all_names.add(tok)
            dep_set.add(tok)

    # Ensure every name has an entry
    for n in all_names:
        deps.setdefault(n, set())

    # Build reverse graph: dependents[dep] = set of tasks that depend on dep
    dependents = {n: set() for n in all_names}
    indeg = {}
    for n in all_names:
        indeg[n] = len(deps[n])
        for d in deps[n]:
            dependents[d].add(n)

    # Kahn's algorithm with lexicographic tie-breaking
    heap = [n for n in all_names if indeg[n] == 0]
    heapq.heapify(heap)

    order = []
    while heap:
        cur = heapq.heappop(heap)
        order.append(cur)
        for dependent in dependents[cur]:
            indeg[dependent] -= 1
            if indeg[dependent] == 0:
                heapq.heappush(heap, dependent)

    if len(order) != len(all_names):
        sys.stdout.write("CYCLE\n")
        return

    out = "\n".join(order)
    if out:
        sys.stdout.write(out + "\n")


if __name__ == "__main__":
    main()
