import sys


def parse(lines):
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
    # Kahn's algorithm with lexicographic smallest ready first.
    # deps: dict name -> set of dependencies (names that must come before)
    # Reverse edges: for each task, which tasks depend on it.
    dependents = {n: [] for n in deps}
    indegree = {}
    for n, ds in deps.items():
        indegree[n] = len(ds)
        for d in ds:
            dependents[d].append(n)

    import heapq
    ready = [n for n in deps if indegree[n] == 0]
    heapq.heapify(ready)

    result = []
    while ready:
        n = heapq.heappop(ready)
        result.append(n)
        for m in dependents[n]:
            indegree[m] -= 1
            if indegree[m] == 0:
                heapq.heappush(ready, m)

    if len(result) != len(deps):
        return None  # cycle
    return result


def solve(lines):
    deps = parse(lines)
    if not deps:
        return ""
    order = topological_order(deps)
    if order is None:
        return "CYCLE\n"
    return "".join(name + "\n" for name in order)


def selftest():
    # Example 1
    inp = ["build: compile test", "test: compile", "compile:"]
    assert solve(inp) == "compile\ntest\nbuild\n"

    # Example 2: cycle
    assert solve(["a: b", "b: a"]) == "CYCLE\n"

    # Empty input prints nothing
    assert solve([]) == ""
    assert solve(["", "   ", ""]) == ""

    # Self dependency => cycle
    assert solve(["a: a"]) == "CYCLE\n"

    # Name only appears as dependency
    out = solve(["a: b"])
    assert out == "b\na\n"

    # Union of dependencies across multiple lines
    out = solve(["a: b", "a: c", "b:", "c:"])
    # b and c ready; b < c; then a
    assert out == "b\nc\na\n"

    # Lexicographic ordering by byte value: uppercase before lowercase
    out = solve(["x: B a", "B:", "a:"])
    assert out == "B\na\nx\n"

    # Names with digits and underscores
    out = solve(["t_2: t_1", "t_1: t0", "t0:"])
    assert out == "t0\nt_1\nt_2\n"

    # Independent tasks sorted lexicographically
    out = solve(["c:", "a:", "b:"])
    assert out == "a\nb\nc\n"

    # Longer chain
    out = solve(["d: c", "c: b", "b: a", "a:"])
    assert out == "a\nb\nc\nd\n"

    # Cycle among subset, with other tasks present
    assert solve(["a:", "b: c", "c: b"]) == "CYCLE\n"

    # Task depending on itself among others
    assert solve(["a:", "b: b"]) == "CYCLE\n"

    # Whitespace handling
    out = solve(["  a :  b   c ", "b:", "c:"])
    assert out == "b\nc\na\n"

    # Mixed ready order: ensure smallest always picked first
    # deps: z ready, a ready, m depends on z
    out = solve(["m: z", "z:", "a:"])
    assert out == "a\nz\nm\n"

    # Dependency that creates cycle only through union
    assert solve(["a: b", "a: c", "b: c", "c: a"]) == "CYCLE\n"


def main():
    data = sys.stdin.read().splitlines()
    sys.stdout.write(solve(data))


if __name__ == "__main__":
    main()
