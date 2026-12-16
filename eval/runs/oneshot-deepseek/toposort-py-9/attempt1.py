import sys
import heapq


def main():
    data = sys.stdin.read()
    lines = data.splitlines()

    # Map name -> set of dependencies
    deps = {}
    # Ensure all tasks exist
    def ensure(name):
        if name not in deps:
            deps[name] = set()

    for line in lines:
        line = line.strip()
        if not line:
            continue
        # Split on first ':'
        if ':' not in line:
            # Per spec, lines are of form name: deps; treat whole as name with no deps
            name = line
            ensure(name)
            continue
        name, rest = line.split(':', 1)
        name = name.strip()
        ensure(name)
        for tok in rest.split():
            ensure(tok)
            deps[name].add(tok)

    # Build reverse graph: for each task, which tasks depend on it
    dependents = {name: set() for name in deps}
    # Compute in-degree = number of dependencies not yet resolved
    indeg = {name: len(deps[name]) for name in deps}

    for name, dset in deps.items():
        for d in dset:
            dependents[d].add(name)

    # Kahn's algorithm with min-heap for lexicographic order
    heap = [name for name in deps if indeg[name] == 0]
    heapq.heapify(heap)

    result = []
    while heap:
        cur = heapq.heappop(heap)
        result.append(cur)
        for nxt in dependents[cur]:
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                heapq.heappush(heap, nxt)

    if len(result) != len(deps):
        sys.stdout.write("CYCLE\n")
    else:
        sys.stdout.write("\n".join(result))
        if result:
            sys.stdout.write("\n")


if __name__ == "__main__":
    main()
