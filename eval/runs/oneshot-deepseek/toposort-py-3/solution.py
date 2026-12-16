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
        # Split at first colon
        idx = line.find(':')
        if idx == -1:
            # No colon: treat as a task with no dependencies? Task says lines are of form name: ...
            # Be safe: treat whole line as name with no deps
            name = line
            rest = ''
        else:
            name = line[:idx].strip()
            rest = line[idx + 1:]
        if not name:
            continue
        all_names.add(name)
        if name not in deps:
            deps[name] = set()
        for tok in rest.split():
            all_names.add(tok)
            deps[name].add(tok)

    # Ensure every name has an entry
    for n in all_names:
        if n not in deps:
            deps[n] = set()

    # Build reverse graph: dependents
    dependents = {n: [] for n in all_names}
    indegree = {n: 0 for n in all_names}

    for n, dset in deps.items():
        indegree[n] = len(dset)
        for d in dset:
            dependents[d].append(n)

    # Kahn's algorithm with min-heap for lexicographic order
    heap = [n for n in all_names if indegree[n] == 0]
    heapq.heapify(heap)

    result = []
    while heap:
        cur = heapq.heappop(heap)
        result.append(cur)
        for dep in dependents[cur]:
            indegree[dep] -= 1
            if indegree[dep] == 0:
                heapq.heappush(heap, dep)

    if len(result) != len(all_names):
        sys.stdout.write("CYCLE\n")
    else:
        sys.stdout.write("\n".join(result))
        if result:
            sys.stdout.write("\n")


if __name__ == "__main__":
    main()
