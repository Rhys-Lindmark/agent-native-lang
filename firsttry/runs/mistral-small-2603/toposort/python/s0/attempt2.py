import sys
from collections import defaultdict, deque

def main():
    # Read input
    tasks = defaultdict(set)
    all_names = set()

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        parts = line.split(':')
        name = parts[0].strip()
        all_names.add(name)
        deps = parts[1].split() if len(parts) > 1 else []
        for dep in deps:
            all_names.add(dep)
        tasks[name].update(deps)

    # Check for cycles using Kahn's algorithm for topological sorting
    # If we can't process all nodes, there's a cycle
    in_degree = {name: 0 for name in all_names}
    for name, deps in tasks.items():
        for dep in deps:
            in_degree[dep] += 1  # Count how many tasks depend on each node

    # Initialize queue with nodes having zero in-degree
    queue = []
    for name in all_names:
        if in_degree[name] == 0:
            queue.append(name)

    # Use a min-heap to always get the lexicographically smallest task
    import heapq
    heapq.heapify(queue)
    topo_order = []

    while queue:
        node = heapq.heappop(queue)
        topo_order.append(node)

        # Decrease in-degree of neighbors
        for neighbor in tasks.get(node, set()):
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                heapq.heappush(queue, neighbor)

    # If topo_order doesn't contain all names, there's a cycle
    if len(topo_order) != len(all_names):
        print("CYCLE")
        return

    # Print the topological order
    for task in topo_order:
        print(task)

if __name__ == "__main__":
    main()
