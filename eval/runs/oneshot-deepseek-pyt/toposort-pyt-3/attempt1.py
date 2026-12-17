import sys
import heapq


def parse_input(lines):
    """Parse lines into a dict mapping task -> set of dependencies."""
    deps = {}
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if ':' in line:
            name, _, rest = line.partition(':')
            name = name.strip()
        else:
            name, rest = line, ''
        if name not in deps:
            deps[name] = set()
        for dep in rest.split():
            deps[name].add(dep)
            if dep not in deps:
                deps[dep] = set()
    return deps


def topological_order(deps):
    """Return list of tasks in dependency order, or None if cycle."""
    # Build reverse edges: dep -> set of tasks that depend on it
    dependents = {name: set() for name in deps}
    indegree = {}
    for name, ds in deps.items():
        indegree[name] = len(ds)
        for d in ds:
            dependents[d].add(name)

    heap = [name for name, deg in indegree.items() if deg == 0]
    heapq.heapify(heap)
    order = []
    while heap:
        cur = heapq.heappop(heap)
        order.append(cur)
        for nxt in dependents[cur]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                heapq.heappush(heap, nxt)
    if len(order) != len(deps):
        return None
    return order


def solve(lines):
    deps = parse_input(lines)
    if not deps:
        return []
    order = topological_order(deps)
    if order is None:
        return ['CYCLE']
    return order


def selftest():
    # Rule: simple chain
    assert solve(['build: compile test', 'test: compile', 'compile:']) == [
        'compile', 'test', 'build']

    # Rule: cycle detection
    assert solve(['a: b', 'b: a']) == ['CYCLE']

    # Rule: self-dependency is a cycle
    assert solve(['a: a']) == ['CYCLE']

    # Rule: empty input prints nothing
    assert solve([]) == []
    assert solve(['', '   ', '']) == []

    # Rule: dependency-only names are tasks
    assert solve(['a: b']) == ['b', 'a']

    # Rule: union of dependencies across multiple lines
    assert solve(['a: b', 'a: c', 'b:', 'c:']) == ['b', 'c', 'a']

    # Rule: lexicographic tie-break by byte value
    # Ready set {a, b, c} -> pick 'a' first; then 'b'; then 'c'
    assert solve(['x: a b c', 'a:', 'b:', 'c:']) == ['a', 'b', 'c', 'x']

    # Rule: lexicographic with mixed ready order
    # tasks: 'b' ready, 'a' ready; pick 'a' then 'b'
    assert solve(['z: a b', 'a:', 'b:']) == ['a', 'b', 'z']

    # Rule: uppercase vs lowercase ordering (byte value: 'A' < 'a')
    assert solve(['x: A a', 'A:', 'a:']) == ['A', 'a', 'x']

    # Rule: digits/underscores in names
    assert solve(['task_1: task_2', 'task_2:']) == ['task_2', 'task_1']

    # Rule: ignored blank lines
    assert solve(['', 'a: b', '', 'b:', '']) == ['b', 'a']

    # Rule: complex ordering
    # deps: d: b c, c: a, b: a, a:
    # ready: a -> then b,c ready -> b -> then c -> then d
    assert solve(['d: b c', 'c: a', 'b: a', 'a:']) == ['a', 'b', 'c', 'd']

    # Rule: cycle detection with extra acyclic parts still prints only CYCLE
    assert solve(['a: b', 'b: a', 'c:']) == ['CYCLE']

    # Rule: single task no deps
    assert solve(['solo:']) == ['solo']

    # Rule: dependency appears only as dep
    assert solve(['top: mid', 'mid: base']) == ['base', 'mid', 'top']

    # Rule: multiple lines same name union
    assert solve(['t: a', 't: b', 'a:', 'b:']) == ['a', 'b', 't']


def main():
    lines = sys.stdin.read().splitlines()
    result = solve(lines)
    if result:
        sys.stdout.write('\n'.join(result) + '\n')


if __name__ == "__main__":
    main()
