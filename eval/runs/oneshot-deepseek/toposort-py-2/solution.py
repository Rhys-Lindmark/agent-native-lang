import sys
import heapq


def main():
    data = sys.stdin.read()
    lines = data.splitlines()

    deps = {}  # name -> set of dependencies

    def ensure(name):
        if name not in deps:
            deps[name] = set()

    for line in lines:
        if not line.strip():
            continue
        if ':' in line:
            name, rest = line.split(':', 1)
        else:
            name, rest = line, ''
        name = name.strip()
        if not name:
            continue
        ensure(name)
        for token in rest.split():
            ensure(token)
            deps[name].add(token)

    # Build reverse graph: dep -> set of tasks that depend on it
    dependents = {name: set() for name in deps}
    indegree = {name: 0 for name in deps}
    for name, ds in deps.items():
        indegree[name] = len(ds)
        for d in ds:
            dependents[d].add(name)

    heap = [name for name in deps if indegree[name] == 0]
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
        return

    out = "\n".join(order)
    if out:
        sys.stdout.write(out + "\n")


if __name__ == "__main__":
    main()
