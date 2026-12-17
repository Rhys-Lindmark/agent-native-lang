import sys


def main():
    data = sys.stdin.read()
    lines = data.splitlines()

    # Parse tasks and dependencies
    deps = {}  # task -> set of dependencies
    all_tasks = set()

    for line in lines:
        line = line.strip()
        if not line:
            continue
        if ':' in line:
            name_part, dep_part = line.split(':', 1)
        else:
            name_part, dep_part = line, ''
        name = name_part.strip()
        if not name:
            continue
        all_tasks.add(name)
        if name not in deps:
            deps[name] = set()
        for tok in dep_part.split():
            all_tasks.add(tok)
            deps[name].add(tok)
            if tok not in deps:
                deps[tok] = set()

    # Ensure every task has an entry
    for t in all_tasks:
        if t not in deps:
            deps[t] = set()

    # Build reverse graph: for each task, who depends on it (dependents)
    # and in-degree = number of dependencies
    dependents = {t: [] for t in all_tasks}
    indeg = {t: len(deps[t]) for t in all_tasks}

    for t in all_tasks:
        for d in deps[t]:
            dependents[d].append(t)

    # Kahn's algorithm with lexicographic smallest selection using a heap
    import heapq
    heap = [t for t in all_tasks if indeg[t] == 0]
    heapq.heapify(heap)

    order = []
    while heap:
        t = heapq.heappop(heap)
        order.append(t)
        for dep in dependents[t]:
            indeg[dep] -= 1
            if indeg[dep] == 0:
                heapq.heappush(heap, dep)

    if len(order) != len(all_tasks):
        sys.stdout.write("CYCLE\n")
    else:
        sys.stdout.write("\n".join(order))
        if order:
            sys.stdout.write("\n")


if __name__ == "__main__":
    main()
