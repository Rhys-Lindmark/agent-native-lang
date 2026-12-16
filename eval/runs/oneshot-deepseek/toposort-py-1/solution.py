import sys
import heapq

def main():
    # Read all lines from stdin
    lines = sys.stdin.read().splitlines()
    
    # Dictionary to store dependencies for each task
    deps = {}
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # Split into task name and dependency list
        if ':' in line:
            name_part, dep_part = line.split(':', 1)
        else:
            # If no colon, treat entire line as task name with no deps
            name_part, dep_part = line, ''
        
        name = name_part.strip()
        if not name:
            continue
        
        # Ensure the task exists in deps
        if name not in deps:
            deps[name] = set()
        
        # Parse dependencies
        dep_tokens = dep_part.split()
        for dep in dep_tokens:
            deps[name].add(dep)
            # Ensure dependency tasks exist
            if dep not in deps:
                deps[dep] = set()
    
    # If no tasks, print nothing
    if not deps:
        return
    
    # Build reverse graph: for each task, which tasks depend on it
    # Also compute in-degree (number of dependencies)
    dependents = {task: [] for task in deps}
    in_degree = {task: 0 for task in deps}
    
    for task, dep_set in deps.items():
        in_degree[task] = len(dep_set)
        for dep in dep_set:
            dependents[dep].append(task)
    
    # Kahn's algorithm with lexicographic tie-breaking using min-heap
    heap = []
    for task in deps:
        if in_degree[task] == 0:
            heapq.heappush(heap, task)
    
    result = []
    while heap:
        current = heapq.heappop(heap)
        result.append(current)
        for dependent in dependents[current]:
            in_degree[dependent] -= 1
            if in_degree[dependent] == 0:
                heapq.heappush(heap, dependent)
    
    # Check for cycle
    if len(result) != len(deps):
        print("CYCLE")
    else:
        for task in result:
            print(task)

if __name__ == "__main__":
    main()
