import sys
from collections import defaultdict, deque

def main():
    # Read input and parse dependencies
    graph = defaultdict(set)
    all_nodes = set()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        parts = line.split(':')
        name = parts[0].strip()
        deps = parts[1].strip().split() if len(parts) > 1 else []
        all_nodes.add(name)
        for dep in deps:
            graph[dep].add(name)  # dep must come before name
            all_nodes.add(dep)

    # Check for cycles using Kahn's algorithm for topological sort
    in_degree = {node: 0 for node in all_nodes}
    for node in graph:
        for neighbor in graph[node]:
            in_degree[neighbor] += 1

    queue = deque()
    for node in all_nodes:
        if in_degree[node] == 0:
            queue.append(node)

    topo_order = []
    while queue:
        # Choose lexicographically smallest node
        node = min(queue)
        queue.remove(node)
        topo_order.append(node)

        for neighbor in graph.get(node, set()):
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)

    # If topological sort doesn't include all nodes, there's a cycle
    if len(topo_order) != len(all_nodes):
        print("CYCLE")
        return

    # Output the topological order
    for node in topo_order:
        print(node)

if __name__ == "__main__":
    main()
