import sys
import heapq


def main():
    deps = {}  # task -> set of dependencies
    tasks = set()

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue

        # Split on the first colon
        if ':' not in line:
            # Not expected per spec, but treat the whole line as a task name
            name = line.strip()
            if name:
                tasks.add(name)
                deps.setdefault(name, set())
            continue

        name_part, rest = line.split(':', 1)
        name = name_part.strip()
        if not name:
            continue

        tasks.add(name)
        deps.setdefault(name, set())

        for dep in rest.split():
            tasks.add(dep)
            deps.setdefault(dep, set())
            deps[name].add(dep)

    if not tasks:
        return

    # Build reverse adjacency: dep -> set of tasks that depend on it
    dependents = {t: set() for t in tasks}
    indegree = {}

    for task in tasks:
        indegree[task] = len(deps[task])
        for d in deps[task]:
            dependents[d].add(task)

    # Kahn's algorithm with a min-heap for lexicographic ordering
    heap = [t for t in tasks if indegree[t] == 0]
    heapq.heapify(heap)

    order = []
    while heap:
        task = heapq.heappop(heap)
        order.append(task)
        for dependent in dependents[task]:
            indegree[dependent] -= 1
            if indegree[dependent] == 0:
                heapq.heappush(heap, dependent)

    if len(order) != len(tasks):
        sys.stdout.write("CYCLE\n")
    else:
        sys.stdout.write("\n".join(order) + "\n")


if __name__ == "__main__":
    main()
