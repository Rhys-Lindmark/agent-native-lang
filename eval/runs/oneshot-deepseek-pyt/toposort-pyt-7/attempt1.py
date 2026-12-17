import sys
import heapq


def parse(lines):
    deps = {}
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        if ':' in line:
            name, _, rest = line.partition(':')
            name = name.strip()
            dep_list = rest.split()
        else:
            name = line
            dep_list = []
        if name not in deps:
            deps[name] = set()
        for d in dep_list:
            deps[name].add(d)
            if d not in deps:
                deps[d] = set()
    return deps


def order_tasks(deps):
    # Compute reverse dependencies and in-degree
    # in-degree = number of dependencies not yet satisfied
    indeg = {}
    rev = {}
    for name in deps:
        indeg[name] = 0
        rev[name] = []
    for name, ds in deps.items():
        indeg[name] = len(ds)
        for d in ds:
            rev[d].append(name)

    heap = [n for n in deps if indeg[n] == 0]
    heapq.heapify(heap)
    result = []
    while heap:
        n = heapq.heappop(heap)
        result.append(n)
        for m in rev[n]:
            indeg[m] -= 1
            if indeg[m] == 0:
                heapq.heappush(heap, m)
    if len(result) != len(deps):
        return None
    return result


def solve(lines):
    deps = parse(lines)
    if not deps:
        return ""
    result = order_tasks(deps)
    if result is None:
        return "CYCLE"
    return "\n".join(result)


def selftest():
    # Rule: basic example
    assert solve(["build: compile test", "test: compile", "compile:"]) == "compile\ntest\nbuild"
    # Rule: cycle
    assert solve(["a: b", "b: a"]) == "CYCLE"
    # Rule: self dependency is a cycle
    assert solve(["a: a"]) == "CYCLE"
    # Rule: empty input prints nothing
    assert solve([]) == ""
    # Rule: blank lines ignored
    assert solve(["", "  ", "x:"]) == "x"
    # Rule: name only as dependency is a task
    assert solve(["a: b"]) == "b\na"
    # Rule: union of dependencies across repeated name lines
    assert solve(["a: b", "a: c", "b:", "c:"]) == "b\nc\na"
    # Rule: lexicographically smallest ready first
    assert solve(["z:", "a:", "m:"]) == "a\nm\nz"
    # Rule: names with digits and underscores
    assert solve(["task_1: dep_2", "dep_2:"]) == "dep_2\ntask_1"
    # Rule: no deps for some tasks, mixed
    assert solve(["b: a", "a:", "c:"]) == "a\nb\nc"
    # Rule: dependency union ordering
    assert solve(["x: y z", "y: z", "z:"]) == "z\ny\nx"
    # Rule: lexicographic byte comparison (digits before letters, uppercase before lowercase)
    assert solve(["b:", "A:", "a:", "1:"]) == "1\nA\na\nb"
    # Rule: diamond dependency
    assert solve(["d: b c", "b: a", "c: a", "a:"]) == "a\nb\nc\nd"
    # Rule: cycle among subset still CYCLE
    assert solve(["a:", "b: c", "c: b"]) == "CYCLE"


if __name__ == "__main__":
    data = sys.stdin.read().splitlines()
    out = solve(data)
    if out:
        sys.stdout.write(out + "\n")
