import sys
import heapq


def main():
    data = sys.stdin.read()
    lines = data.splitlines()

    deps = {}          # name -> set of dependencies
    all_names = set()

    for line in lines:
        if not line.strip():
            continue
        if ':' not in line:
            # Not matching expected format; skip defensively
            continue
        name_part, dep_part = line.split(':', 1)
        name = name_part.strip()
        if not name:
            continue
        all_names.add(name)
        dep_tokens = dep_part.split()
        if name not in deps:
            deps[name] = set()
        for d in dep_tokens:
            all_names.add(d)
            deps[name].add(d)

    # Ensure every task has an entry
    for n in all_names:
        if n not in deps:
            deps[n] = set()

    # Build reverse graph: for each task, who depends on it
    dependents = {n: [] for n in all_names}
    indegree = {n: 0 for n in all_names}

    for n in all_names:
        # indegree = number of dependencies this task has
        indegree[n] = len(deps[n])
        for d in deps[n]:
            dependents[d].append(n)

    # Kahn's algorithm with lexicographic min-heap
    heap = [n for n in all_names if indegree[n] == 0]
    heapq.heapify(heap)

    order = []
    while heap:
        cur = heapq.heappop(heap)
        order.append(cur)
        for nxt in dependents[cur]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                heapq.heappush(heap, nxt)

    if len(order) != len(all_names):
        sys.stdout.write("CYCLE\n")
    else:
        sys.stdout.write("\n".join(order))
        if order:
            sys.stdout.write("\n")


if __name__ == "__main__":
    main()
