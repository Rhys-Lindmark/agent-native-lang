import sys
from collections import defaultdict
import heapq

def main():
    data = sys.stdin.read()
    lines = data.splitlines()
    
    deps = defaultdict(set)
    nodes = set()
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if ':' not in line:
            # According to spec, lines are of form name: deps. Treat malformed as name with no deps?
            # Safer: treat whole line as name with empty deps.
            name = line.strip()
            nodes.add(name)
            deps[name]  # ensure present
            continue
        name, rest = line.split(':', 1)
        name = name.strip()
        nodes.add(name)
        rest = rest.strip()
        if rest:
            for d in rest.split():
                d = d.strip()
                if d:
                    nodes.add(d)
                    deps[name].add(d)
        else:
            deps[name]
    
    # Build reverse graph: for each node, who depends on it (dependents)
    dependents = defaultdict(set)
    indegree = {}
    for n in nodes:
        indegree[n] = 0
    for n in nodes:
        for d in deps.get(n, ()):
            dependents[d].add(n)
            indegree[n] += 1
    
    # Kahn's algorithm with lexicographic min-heap
    heap = [n for n in nodes if indegree[n] == 0]
    heapq.heapify(heap)
    
    order = []
    while heap:
        cur = heapq.heappop(heap)
        order.append(cur)
        for dep in dependents.get(cur, ()):
            indegree[dep] -= 1
            if indegree[dep] == 0:
                heapq.heappush(heap, dep)
    
    if len(order) != len(nodes):
        sys.stdout.write("CYCLE\n")
    else:
        sys.stdout.write("\n".join(order))
        if order:
            sys.stdout.write("\n")

if __name__ == "__main__":
    main()
