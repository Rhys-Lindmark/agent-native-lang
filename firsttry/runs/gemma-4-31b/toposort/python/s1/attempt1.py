import sys
import heapq
from collections import defaultdict

def solve():
    # Read all input from stdin
    input_data = sys.stdin.read()
    if not input_data.strip():
        return

    # adj maps a task to the set of tasks that depend on it
    adj = defaultdict(set)
    # in_degree maps a task to the number of tasks it depends on
    in_degree = defaultdict(int)
    # all_tasks keeps track of every task encountered
    all_tasks = set()

    # Parse input lines
    for line in input_data.splitlines():
        line = line.strip()
        if not line:
            continue
        
        if ':' not in line:
            continue
            
        parts = line.split(':', 1)
        task_name = parts[0].strip()
        deps_str = parts[1].strip()
        deps = deps_str.split() if deps_str else []

        if not task_name:
            continue

        all_tasks.add(task_name)
        
        # Dependencies are the union across multiple lines for the same task
        # To handle duplicates and avoid over-counting in_degree, 
        # we track which dependencies we've already added for this task.
        # However, the prompt says "union", so we must handle the global state.
        # We'll use a set of pairs (task, dep) to avoid counting the same edge twice.
        
    # Re-parsing with a global set of edges to handle the "union" requirement
    edges = set()
    all_tasks = set()
    
    # Reset and parse properly
    for line in input_data.splitlines():
        line = line.strip()
        if not line or ':' not in line:
            continue
        parts = line.split(':', 1)
        u = parts[0].strip()
        if not u: continue
        all_tasks.add(u)
        deps = parts[1].split()
        for v in deps:
            all_tasks.add(v)
            edges.add((u, v)) # u depends on v

    # Build the graph: v -> u (v is a dependency for u)
    graph = defaultdict(list)
    in_degree = {task: 0 for task in all_tasks}
    
    for u, v in edges:
        # u depends on v, so edge is v -> u
        graph[v].append(u)
        in_degree[u] += 1

    # Kahn's Algorithm with a Min-Heap for lexicographical order
    queue = [task for task in all_tasks if in_degree[task] == 0]
    heapq.heapify(queue)
    
    result = []
    while queue:
        current = heapq.heappop(queue)
        result.append(current)
        
        for neighbor in graph[current]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                heapq.heappush(queue, neighbor)

    # Check for cycles
    if len(result) < len(all_tasks):
        print("CYCLE")
    else:
        for task in result:
            print(task)

if __name__ == "__main__":
    solve()
