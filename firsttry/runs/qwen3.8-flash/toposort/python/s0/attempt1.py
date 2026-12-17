import sys
import heapq
from collections import defaultdict

def main():
    # Read all non-blank lines
    lines = []
    for line in sys.stdin:
        stripped = line.strip()
        if stripped:
            lines.append(stripped)
    
    # If no valid lines, output nothing
    if not lines:
        return
    
    # Parse dependencies
    # task_deps[task] = set of tasks it depends on
    task_deps = defaultdict(set)
    all_tasks = set()
    
    for line in lines:
        # Split into name and rest
        if ':' not in line:
            continue
        
        parts = line.split(':', 1)
        name = parts[0].strip()
        
        if not name:
            continue
            
        all_tasks.add(name)
        
        # Parse dependencies
        dep_str = parts[1].strip()
        if dep_str:
            deps = dep_str.split()
            for dep in deps:
                dep = dep.strip()
                if dep:
                    all_tasks.add(dep)
                    task_deps[name].add(dep)
    
    # Build in-degree count and reverse graph
    # in_degree[task] = number of tasks that depend on it? 
    # Actually: we need to track how many dependencies each task has
    # And for topological sort, when we process a task, we reduce in-degree of tasks that depend on it
    
    # Let me reconsider: 
    # task A depends on B means B must come before A
    # So edge from B -> A (B is prerequisite for A)
    # In-degree of A = number of prerequisites A has
    # When we process B, we decrement in-degree of all tasks that depend on B
    
    # Build prerequisite graph: prereq[task] = set of tasks that must come before it
    # This is exactly task_deps
    # And successor graph: succ[task] = set of tasks that depend on it (for updating in-degrees)
    
    succ = defaultdict(set)
    in_degree = {}
    
    for task in all_tasks:
        in_degree[task] = len(task_deps[task])
        for dep in task_deps[task]:
            succ[dep].add(task)
    
    # Check for self-loops (cycle)
    for task in all_tasks:
        if task in task_deps[task]:
            print("CYCLE")
            return
    
    # Kahn's algorithm with min-heap for lexicographic order
    heap = []
    for task in all_tasks:
        if in_degree[task] == 0:
            heapq.heappush(heap, task)
    
    result = []
    while heap:
        task = heapq.heappop(heap)
        result.append(task)
        
        for next_task in succ[task]:
            in_degree[next_task] -= 1
            if in_degree[next_task] == 0:
                heapq.heappush(heap, next_task)
    
    # Check if cycle exists (not all tasks processed)
    if len(result) != len(all_tasks):
        print("CYCLE")
        return
    
    for task in result:
        print(task)

if __name__ == "__main__":
    main()
