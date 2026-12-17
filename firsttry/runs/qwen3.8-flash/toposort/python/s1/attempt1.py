import sys

def main():
    # Read all input from stdin
    input_text = sys.stdin.read()
    
    # Parse lines to build dependency graph
    # dependencies[name] = set of tasks that `name` depends on (must come before)
    # We also need to track all task names
    
    all_tasks = set()
    deps = {}  # name -> set of prerequisite names
    
    for line in input_text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        
        # Check if line contains a colon
        if ':' not in stripped:
            continue
        
        # Split on first colon
        idx = stripped.index(':')
        name_part = stripped[:idx].strip()
        dep_part = stripped[idx+1:].strip()
        
        if not name_part:
            continue
        
        # The name itself is a task
        all_tasks.add(name_part)
        
        # Parse dependencies
        if dep_part:
            dep_list = dep_part.split()
            for d in dep_list:
                if d:
                    all_tasks.add(d)
                    if name_part not in deps:
                        deps[name_part] = set()
                    deps[name_part].add(d)
    
    # Ensure all tasks have an entry in deps (even if empty)
    for t in all_tasks:
        if t not in deps:
            deps[t] = set()
    
    # Now perform topological sort with lexicographic ordering
    # Kahn's algorithm using a priority queue (min-heap by byte value)
    
    import heapq
    
    # Compute in-degree for each node
    # In our case, "in-degree" means number of prerequisites that haven't been processed yet
    # Actually, let's think differently: 
    # For each task, the number of tasks it depends on that are still pending.
    # When we process a task, we reduce the count for tasks that depend on it.
    
    # Let's build reverse mapping: who depends on whom?
    # rev_deps[x] = set of tasks that depend on x (i.e., x must come before those tasks)
    rev_deps = {t: set() for t in all_tasks}
    for t in all_tasks:
        for d in deps[t]:
            rev_deps[d].add(t)
    
    # indegree[t] = number of unsatisfied prerequisites for t
    indegree = {}
    for t in all_tasks:
        indegree[t] = len(deps[t])
    
    # Initialize heap with all tasks that have indegree 0
    heap = []
    for t in all_tasks:
        if indegree[t] == 0:
            heapq.heappush(heap, t.encode('utf-8'))  # Use bytes for correct byte-value comparison
    
    result = []
    while heap:
        current_bytes = heapq.heappop(heap)
        current = current_bytes.decode('utf-8')
        result.append(current)
        
        # For each task that depends on current, reduce its indegree
        for dependent in rev_deps[current]:
            indegree[dependent] -= 1
            if indegree[dependent] == 0:
                heapq.heappush(heap, dependent.encode('utf-8'))
    
    # If we couldn't process all tasks, there's a cycle
    if len(result) != len(all_tasks):
        print("CYCLE")
    else:
        for r in result:
            print(r)

if __name__ == '__main__':
    main()
