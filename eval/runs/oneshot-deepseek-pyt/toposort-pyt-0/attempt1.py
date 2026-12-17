import sys
import heapq


def parse(lines):
    """Parse input lines into a dict name -> set of deps."""
    deps = {}
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if ":" not in line:
            # Treat as a name with no deps (defensive; spec says form name: ...)
            name = line
            deps.setdefault(name, set())
            continue
        name, _, rest = line.partition(":")
        name = name.strip()
        deps.setdefault(name, set())
        for dep in rest.split():
            deps[name].add(dep)
            deps.setdefault(dep, set())
    return deps


def topo_order(deps):
    """Return list of names in dependency order, or None if cycle."""
    # Build reverse edges (dependents) and indegree (number of deps remaining)
    dependents = {n: set() for n in deps}
    indegree = {}
    for n, ds in deps.items():
        indegree[n] = len(ds)
        for d in ds:
            dependents[d].add(n)

    heap = [n for n in deps if indegree[n] == 0]
    heapq.heapify(heap)
    result = []
    while heap:
        n = heapq.heappop(heap)
        result.append(n)
        for m in dependents[n]:
            indegree[m] -= 1
            if indegree[m] == 0:
                heapq.heappush(heap, m)

    if len(result) != len(deps):
        return None
    return result


def solve(text):
    deps = parse(text.splitlines())
    order = topo_order(deps)
    if order is None:
        return "CYCLE\n"
    if not order:
        return ""
    return "\n".join(order) + "\n"


def selftest():
    # Basic example
    inp = "build: compile test\ntest: compile\ncompile:\n"
    assert solve(inp) == "compile\ntest\nbuild\n"

    # Cycle
    assert solve("a: b\nb: a\n") == "CYCLE\n"

    # Self cycle
    assert solve("a: a\n") == "CYCLE\n"

    # Empty input
    assert solve("") == ""

    # Blank lines ignored
    assert solve("\n\nx:\n\n") == "x\n"

    # Dependency-only name is a task
    assert solve("a: b\n") == "b\na\n"

    # Union across repeated lines
    out = solve("a: b\nb:\na: c\nc:\n")
    assert out == "b\nc\na\n" or out == "c\nb\na\n"
    # lexicographically smallest ready first: b and c ready -> b first
    assert out == "b\nc\na\n"

    # Lexicographic tie-break by byte value
    # Tasks z, m, a all independent
    out = solve("z:\nm:\na:\n")
    assert out == "a\nm\nz\n"

    # Lexicographic among ready after some deps resolved
    # d depends on b and c; b, c, a independent
    out = solve("d: b c\nb:\nc:\na:\n")
    # ready initially: a,b,c -> a; then b,c -> b; then c; then d
    assert out == "a\nb\nc\nd\n"

    # Cycle with extra independent task
    out = solve("x:\na: b\nb: a\n")
    assert out == "CYCLE\n"

    # Multiple deps, order unaffected by insertion
    out = solve("c: a b\na:\nb:\n")
    assert out == "a\nb\nc\n"

    # Repeated dependency lines union, one cycle detected
    assert solve("a: b\nb: c\nc: a\n") == "CYCLE\n"

    # Names with digits and underscores
    out = solve("t_1: dep_2\ndep_2:\n")
    assert out == "dep_2\nt_1\n"

    # Larger chain
    out = solve("e: d\nd: c\nc: b\nb: a\na:\n")
    assert out == "a\nb\nc\nd\ne\n"

    # Multiple roots, ensure smallest first at each step
    out = solve("f: a\nb:\na:\n")
    # ready: a, b -> a; then b, f -> b; then f
    assert out == "a\nb\nf\n"


if __name__ == "__main__":
    data = sys.stdin.read()
    sys.stdout.write(solve(data))
