import sys
import heapq


def parse_input(lines):
    """Parse lines into a dict: name -> set of dependencies.
    Returns (graph, all_names)."""
    graph = {}
    all_names = set()

    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        if ':' in line:
            name, deps_part = line.split(':', 1)
        else:
            name, deps_part = line, ''
        name = name.strip()
        if not name:
            continue
        deps = deps_part.split()
        all_names.add(name)
        if name not in graph:
            graph[name] = set()
        for d in deps:
            all_names.add(d)
            graph[name].add(d)

    # ensure every name has an entry
    for n in all_names:
        graph.setdefault(n, set())
    return graph, all_names


def topological_order(graph, all_names):
    """Return list of names in dependency order, or None if cycle."""
    # in-degree = number of dependencies (edges dep -> name)
    indeg = {n: 0 for n in all_names}
    # dependents: dep -> set of names depending on it
    dependents = {n: set() for n in all_names}
    for name, deps in graph.items():
        for d in deps:
            indeg[name] += 1
            dependents[d].add(name)

    # ready = tasks with no unmet dependencies
    heap = [n for n in all_names if indeg[n] == 0]
    heapq.heapify(heap)

    result = []
    while heap:
        cur = heapq.heappop(heap)
        result.append(cur)
        for nxt in dependents[cur]:
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                heapq.heappush(heap, nxt)

    if len(result) != len(all_names):
        return None
    return result


def solve(lines):
    graph, all_names = parse_input(lines)
    if not all_names:
        return []
    order = topological_order(graph, all_names)
    if order is None:
        return ['CYCLE']
    return order


def selftest():
    # Rule: basic dependency order example
    out = solve([
        "build: compile test",
        "test: compile",
        "compile:",
    ])
    assert out == ["compile", "test", "build"], out

    # Rule: cycle detection (a<->b)
    out = solve(["a: b", "b: a"])
    assert out == ["CYCLE"], out

    # Rule: self-dependency is a cycle
    out = solve(["x: x"])
    assert out == ["CYCLE"], out

    # Rule: empty input prints nothing
    out = solve([])
    assert out == [], out

    # Rule: blank lines ignored
    out = solve(["", "  ", "a:", ""])
    assert out == ["a"], out

    # Rule: name only appearing as dependency is still a task
    out = solve(["a: b"])
    assert out == ["b", "a"], out

    # Rule: same name on several lines, deps are union
    out = solve(["a: b", "a: c", "b:", "c:"])
    assert out == ["b", "c", "a"], out
    # union means both deps required; ensure order b,c before a
    assert out.index("a") == 2

    # Rule: lexicographically smallest ready task first
    out = solve(["z:", "y:", "x:"])
    assert out == ["x", "y", "z"], out

    # Rule: lexicographic tie-break with dependencies
    # after 'a' done, b and c ready -> b first
    out = solve(["a:", "b: a", "c: a"])
    assert out == ["a", "b", "c"], out

    # Rule: lexicographic ordering by byte value (digits < uppercase < lowercase)
    out = solve(["B:", "a:", "0:"])
    assert out == ["0", "B", "a"], out

    # Rule: dependency appearing only as dep with no explicit line
    out = solve(["top: mid", "mid: base"])
    assert out == ["base", "mid", "top"], out

    # Rule: multiple independent chains interleave by smallest ready
    out = solve(["b: a", "a:", "d: c", "c:"])
    assert out == ["a", "b", "c", "d"], out

    # Rule: cycle among subset still reports CYCLE
    out = solve(["a:", "b: c", "c: b"])
    assert out == ["CYCLE"], out

    # Rule: longer chain ordering
    out = solve(["d: c", "c: b", "b: a", "a:"])
    assert out == ["a", "b", "c", "d"], out


def main():
    data = sys.stdin.read().splitlines()
    out = solve(data)
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
