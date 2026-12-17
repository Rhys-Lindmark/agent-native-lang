import sys

def main():
    lines = sys.stdin.read().splitlines()
    
    deps = {}  # name -> set of dependencies
    all_tasks = set()
    
    for line in lines:
        if not line.strip():
            continue
        if ':' not in line:
            # Not expected per spec, but handle gracefully
            name = line.strip()
            if name:
                all_tasks.add(name)
                deps.setdefault(name, set())
            continue
        name, _, rest = line.partition(':')
        name = name.strip()
        if not name:
            continue
        all_tasks.add(name)
        deps.setdefault(name, set())
        for tok in rest.split():
            all_tasks.add(tok)
            deps[name].add(tok)
            deps.setdefault(tok, set())
    
    # Kahn's algorithm with lexicographically smallest ready first
    # indegree = number of unresolved dependencies
    indegree = {t: len(deps[t]) for t in all_tasks}
    # reverse adjacency: dep -> dependents
    dependents = {t: [] for t in all_tasks}
    for t in all_tasks:
        for d in deps[t]:
            dependents[d].append(t)
    
    import heapq
    heap = [t for t in all_tasks if indegree[t] == 0]
    heapq.heapify(heap)
    
    result = []
    while heap:
        t = heapq.heappop(heap)
        result.append(t)
        for dep in dependents[t]:
            indegree[dep] -= 1
            if indegree[dep] == 0:
                heapq.heappush(heap, dep)
    
    if len(result) != len(all_tasks):
        sys.stdout.write("CYCLE\n")
        return
    
    sys.stdout.write("\n".join(result))
    if result:
        sys.stdout.write("\n")

if __name__ == "__main__":
    main()
