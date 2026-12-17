import sys
import heapq


def parse(lines):
    """Parse input lines into (tasks, deps) where deps maps name -> set of deps."""
    deps = {}
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if ':' in line:
            name, rest = line.split(':', 1)
            name = name.strip()
            dep_tokens = rest.split()
        else:
            name = line
            dep_tokens = []
        if name not in deps:
            deps[name] = set()
        for d in dep_tokens:
            deps[name].add(d)
            if d not in deps:
                deps[d] = set()
    return deps


def topological_order(deps):
    """Return list of tasks in dependency order (lexicographically smallest first
    among ready tasks), or None if there's a cycle."""
    # Build reverse edges: for each task, which tasks depend on it
    dependents = {name: [] for name in deps}
    indegree = {}
    for name, ds in deps.items():
        indegree[name] = len(ds)
        for d in ds:
            dependents[d].append(name)

    # Ready = indegree 0
    ready = [name for name, deg in indegree.items() if deg == 0]
    heapq.heapify(ready)

    result = []
    while ready:
        name = heapq.heappop(ready)
        result.append(name)
        for dep in dependents[name]:
            indegree[dep] -= 1
            if indegree[dep] == 0:
                heapq.heappush(ready, dep)

    if len(result) != len(deps):
        return None
    return result


def solve(lines):
    deps = parse(lines)
    order = topological_order(deps)
    if order is None:
        return "CYCLE\n"
    return "".join(name + "\n" for name in order)


def selftest():
    # Example 1
    assert solve(["build: compile test", "test: compile", "compile:"]) == "compile\ntest\nbuild\n"
    # Example 2 (cycle)
    assert solve(["a: b", "b: a"]) == "CYCLE\n"
    # Empty input
    assert solve([]) == ""
    assert solve(["", "   ", ""]) == ""
    # Self-dependency is a cycle
    assert solve(["a: a"]) == "CYCLE\n"
    # Single task
    assert solve(["x:"]) == "x\n"
    # Task only appearing as dependency
    assert solve(["a: b"]) == "b\na\n"
    # Union of dependencies across multiple lines
    assert solve(["a: b", "a: c", "b:", "c:"]) == "b\nc\na\n"
    # Lexicographic ordering among ready tasks
    assert solve(["z:", "y:", "x:"]) == "x\ny\nz\n"
    # Lexicographic by byte value: uppercase before lowercase
    assert solve(["b:", "A:", "a:"]) == "A\na\nb\n"
    # Chain
    assert solve(["c: b", "b: a", "a:"]) == "a\nb\nc\n"
    # Diamond
    assert solve(["d: b c", "b: a", "c: a", "a:"]) == "a\nb\nc\nd\n"
    # Multiple dependencies with ordering choice
    assert solve(["x: a b", "a:", "b:"]) == "a\nb\nx\n"
    # Cycle among subset, other tasks present
    assert solve(["a: b", "b: a", "c:"]) == "CYCLE\n"
    # Duplicate dependency listed twice
    assert solve(["a: b b", "b:"]) == "b\na\n"
    # Name with digits and underscores
    assert solve(["task_1: task_2", "task_2:"]) == "task_2\ntask_1\n"
    # Long chain, lexicographic tie-breaking
    assert solve(["c: a", "b: a", "a:"]) == "a\nb\nc\n"
    # Dependency ordering: only one ready at a time
    assert solve(["a: b", "b: c", "c: d", "d:"]) == "d\nc\nb\na\n"
    # Cycle with self plus other
    assert solve(["a: a b", "b:"]) == "CYCLE\n"


if __name__ == "__main__":
    data = sys.stdin.read().splitlines()
    sys.stdout.write(solve(data))
