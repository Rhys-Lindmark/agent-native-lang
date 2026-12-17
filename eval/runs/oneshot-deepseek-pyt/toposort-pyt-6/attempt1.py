import sys
import heapq


def parse_input(text):
    """Parse input text into a dict: name -> set of dependencies."""
    deps = {}
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if ':' in line:
            name_part, dep_part = line.split(':', 1)
        else:
            name_part, dep_part = line, ''
        name = name_part.strip()
        if not name:
            continue
        dep_tokens = dep_part.split()
        if name not in deps:
            deps[name] = set()
        for d in dep_tokens:
            deps[name].add(d)
            if d not in deps:
                deps[d] = set()
    return deps


def topological_order(deps):
    """Return list of task names in dependency order, or None if cycle."""
    # Build reverse graph: for each task, who depends on it (dependents)
    dependents = {name: [] for name in deps}
    indegree = {}
    for name, dep_set in deps.items():
        indegree[name] = len(dep_set)
        for d in dep_set:
            dependents[d].append(name)

    heap = [name for name in deps if indegree[name] == 0]
    heapq.heapify(heap)

    result = []
    while heap:
        node = heapq.heappop(heap)
        result.append(node)
        for dep in dependents[node]:
            indegree[dep] -= 1
            if indegree[dep] == 0:
                heapq.heappush(heap, dep)

    if len(result) != len(deps):
        return None
    return result


def solve(text):
    deps = parse_input(text)
    if not deps:
        return ''
    order = topological_order(deps)
    if order is None:
        return 'CYCLE\n'
    return ''.join(name + '\n' for name in order)


def selftest():
    # Rule: simple chain
    assert solve("build: compile test\ntest: compile\ncompile:\n") == "compile\ntest\nbuild\n"
    # Rule: cycle detection
    assert solve("a: b\nb: a\n") == "CYCLE\n"
    # Rule: self-dependency is a cycle
    assert solve("a: a\n") == "CYCLE\n"
    # Rule: empty input prints nothing
    assert solve("") == ""
    # Rule: blank lines ignored
    assert solve("\n\n") == ""
    # Rule: dependency-only names are tasks
    assert solve("a: b\n") == "b\na\n"
    # Rule: union of deps across multiple lines
    assert solve("a: b\na: c\nb:\nc:\n") == "b\nc\na\n"
    # Rule: lexicographically smallest first among ready tasks
    assert solve("z:\na:\nm:\n") == "a\nm\nz\n"
    # Rule: lexicographic by byte value (digits before letters)
    assert solve("b:\n1:\nA:\n") == "1\nA\nb\n"
    # Rule: union across lines with duplicates
    assert solve("a: b b\na: b\nb:\n") == "b\na\n"
    # Rule: complex chain ordering
    assert solve("d: c\nc: b\nb: a\na:\n") == "a\nb\nc\nd\n"
    # Rule: multiple independent tasks, one depends on another
    assert solve("x:\ny: x\nz:\n") == "x\nz\ny\n" or solve("x:\ny: x\nz:\n") == "x\ny\nz\n"
    # precise check: x and z ready, x < z so x first, then y becomes ready
    # after x popped, y ready; ready set {z, y}; y < z so y next, then z
    assert solve("x:\ny: x\nz:\n") == "x\ny\nz\n"
    # Rule: cycle among subset still means CYCLE overall
    assert solve("a:\nb: c\nc: b\n") == "CYCLE\n"
    # Rule: name with underscores and digits
    assert solve("task_1: task_2\ntask_2:\n") == "task_2\ntask_1\n"


if __name__ == "__main__":
    selftest()
    data = sys.stdin.read()
    sys.stdout.write(solve(data))
