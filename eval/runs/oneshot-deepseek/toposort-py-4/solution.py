import sys
import heapq


def main():
    data = sys.stdin.read().splitlines()

    deps = {}  # name -> set of dependencies

    def ensure(name):
        if name not in deps:
            deps[name] = set()

    for line in data:
        line = line.strip()
        if not line:
            continue
        if ':' not in line:
            # Not expected per spec, but be tolerant: treat as a name with no deps
            ensure(line)
            continue
        name, _, rest = line.partition(':')
        name = name.strip()
        ensure(name)
        for token in rest.split():
            ensure(token)
            deps[name].add(token)

    # Build reverse graph: for each task, who depends on it
    dependents = {name: set() for name in deps}
    indegree = {name: len(deps[name]) for name in deps}
    for name, dset in deps.items():
        for d in dset:
            dependents[d].add(name)

    # Kahn's algorithm with lexicographic tie-breaking
    heap = [name for name, deg in indegree.items() if deg == 0]
    heapq.heapify(heap)

    order = []
    while heap:
        cur = heapq.heappop(heap)
        order.append(cur)
        for nxt in dependents[cur]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                heapq.heappush(heap, nxt)

    if len(order) != len(deps):
        sys.stdout.write("CYCLE\n")
    else:
        sys.stdout.write("\n".join(order))
        if order:
            sys.stdout.write("\n")


if __name__ == "__main__":
    main()
