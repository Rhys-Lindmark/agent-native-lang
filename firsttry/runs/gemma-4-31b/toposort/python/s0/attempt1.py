import sys
import heapq

def solve():
    # Read all input from stdin
    input_data = sys.stdin.read()
    if not input_data.strip():
        return

    # adj: task -> list of tasks that depend on it
    # in_degree: task -> number of dependencies it has
    adj = {}
    in_degree = {}
    all_tasks = set()

    # Parse input
    for line in input_data.splitlines():
        line = line.strip()
        if not line:
            continue
        
        if ':' not in line:
            continue
            
        parts = line.split(':', 1)
        name = parts[0].strip()
        deps_str = parts[1].strip()
        deps = deps_str.split() if deps_str else []
        
        if not name:
            continue
            
        all_tasks.add(name)
        if name not in in_degree:
            in_degree[name] = 0
            
        for dep in deps:
            all_tasks.add(dep)
            if dep not in in_degree:
                in_degree[dep] = 0
            
            # The task 'name' depends on 'dep'
            # So 'dep' must come before 'name'
            if dep not in adj:
                adj[dep] = []
            adj[dep].append(name)
            in_degree[name] += 1

    # Kahn's algorithm for topological sort
    # Use a min-heap to ensure lexicographical order when multiple tasks are ready
    queue = [task for task in all_tasks if in_degree.get(task, 0) == 0]
    heapq.heapify(queue)
    
    result = []
    
    while queue:
        current = heapq.heappop(queue)
        result.append(current)
        
        for neighbor in adj.get(current, []):
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                heapq.heappush(queue, neighbor)
                
    # If the result list doesn't contain all tasks, there's a cycle
    if len(result) < len(all_tasks):
        print("CYCLE")
    else:
        for task in result:
            print(task)

if __name__ == "__main__":
    solve()
