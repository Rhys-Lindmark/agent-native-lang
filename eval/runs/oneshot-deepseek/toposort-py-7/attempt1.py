import sys
import heapq


def main():
    deps = {}
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        if ':' not in line:
            # Not matching spec; treat entire line as a name with no deps
            name = line
            if name not in deps:
                deps[name] = set()
            continue
        name, rest = line.split(':', 1)
        name = name.strip()
        if name not in deps:
            deps[name] = set()
        for tok in rest.split():
            deps[name].add(tok)
            if tok not in deps:
                deps[tok] = set()

    if not deps:
        return

    # Build reverse edges: dependents[d] = set of tasks that depend on d
    dependents = {name: set() for name in deps}
    indegree = {}
    for name, ds in deps.items():
        indegree[name] = len(ds)
        for d in ds:
            dependents[d].add(name)

    heap = [name for name, deg in indegree.items() if deg == 0]
    heapq.heapify(heap)

    result = []
    while heap:
        node = heapq.heappop(heap)
        result.append(node)
        for dep in dependents[node]:
            indegree[dep] -= 1
            if indegree[dep] == 0:
                heapq.heappush(heap, dep)

    if len(result) != len(deps):
        sys.stdout.write("CYCLE\n")
    else:
        sys.stdout.write("\n".join(result) + "\n")


if __name__ == "__main__":
    main()
