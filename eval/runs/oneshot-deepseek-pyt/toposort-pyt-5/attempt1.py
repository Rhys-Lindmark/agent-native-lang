import sys
import heapq


def parse_lines(lines):
    """Parse input lines into a dict mapping task -> set of dependencies."""
    deps = {}
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if ":" in line:
            name, _, rest = line.partition(":")
        else:
            name, rest = line, ""
        name = name.strip()
        if not name:
            continue
        # Ensure the task exists
        if name not in deps:
            deps[name] = set()
        for token in rest.split():
            deps[name].add(token)
            if token not in deps:
                deps[token] = set()
    return deps


def topological_order(deps):
    """Return list of tasks in dependency order, or None if there is a cycle."""
    # Compute indegree: number of dependencies not yet satisfied
    indegree = {task: len(dset) for task, dset in deps.items()}
    # Build reverse adjacency: dependency -> list of tasks depending on it
    dependents = {task: [] for task in deps}
    for task, dset in deps.items():
        for d in dset:
            dependents[d].append(task)

    # Ready tasks: those with zero dependencies
    heap = [task for task, deg in indegree.items() if deg == 0]
    heapq.heapify(heap)

    result = []
    while heap:
        task = heapq.heappop(heap)
        result.append(task)
        for dependent in dependents[task]:
            indegree[dependent] -= 1
            if indegree[dependent] == 0:
                heapq.heappush(heap, dependent)

    if len(result) != len(deps):
        return None
    return result


def solve(lines):
    deps = parse_lines(lines)
    order = topological_order(deps)
    if order is None:
        return "CYCLE"
    return "\n".join(order)


def selftest():
    # Rule: basic example
    lines = ["build: compile test", "test: compile", "compile:"]
    assert solve(lines) == "compile\ntest\nbuild"

    # Rule: cycle detection
    assert solve(["a: b", "b: a"]) == "CYCLE"

    # Rule: self-dependency is a cycle
    assert solve(["a: a"]) == "CYCLE"

    # Rule: empty input prints nothing
    assert solve([]) == ""
    assert solve(["", "   ", ""]) == ""

    # Rule: dependency-only names are still tasks
    assert solve(["a: b c"]) == "b\nc\na"

    # Rule: union of dependencies across multiple lines
    assert solve(["a: b", "a: c", "b:", "c:"]) == "b\nc\na"

    # Rule: lexicographically smallest ready task first
    # b and c ready, then a. Sorted: b, c, a
    assert solve(["a: b c", "b:", "c:"]) == "b\nc\na"
    # All independent: sorted order
    assert solve(["z:", "a:", "m:"]) == "a\nm\nz"

    # Rule: lexicographic by byte value (uppercase before lowercase)
    assert solve(["b:", "A:", "a:"]) == "A\na\nb"

    # Rule: task with no dependencies alone
    assert solve(["solo:"]) == "solo"

    # Rule: chain
    assert solve(["c: b", "b: a", "a:"]) == "a\nb\nc"

    # Rule: diamond
    lines = ["d: b c", "b: a", "c: a", "a:"]
    assert solve(lines) == "a\nb\nc\nd"

    # Rule: whitespace around colon and multiple spaces between deps
    assert solve(["  a  :   b    c  ", "b:", "c:"]) == "b\nc\na"

    # Rule: names with digits and underscores
    assert solve(["x_1: y2", "y2:"]) == "y2\nx_1"

    # Rule: cycle among subset, other tasks fine -> CYCLE
    assert solve(["a:", "b: c", "c: b"]) == "CYCLE"

    # Rule: duplicate dependency listed twice
    assert solve(["a: b b", "b:"]) == "b\na"

    # Rule: multiple independent chains interleaved lexicographically
    lines = ["a: c", "b: d", "c:", "d:"]
    # ready: c, d -> c then a ready (a), d -> d, then b ready? after d, b ready.
    # Step: heap {c,d} pop c -> a ready push a. heap {a,d} pop a. heap {d} pop d -> b ready. pop b.
    assert solve(lines) == "c\na\nd\nb"


def main():
    data = sys.stdin.read().splitlines()
    out = solve(data)
    if out:
        sys.stdout.write(out + "\n")


if __name__ == "__main__":
    main()
