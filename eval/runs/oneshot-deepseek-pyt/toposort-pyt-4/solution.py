import sys
import heapq


def parse_input(text):
    """Parse input text into a dict mapping task name -> set of dependencies."""
    deps = {}
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if ":" in line:
            name, rest = line.split(":", 1)
            name = name.strip()
            dep_tokens = rest.split()
        else:
            name = line.strip()
            dep_tokens = []
        if name not in deps:
            deps[name] = set()
        for d in dep_tokens:
            deps[name].add(d)
            if d not in deps:
                deps[d] = set()
    return deps


def topo_sort(deps):
    """Return list of tasks in dependency order, or None if cycle exists.

    deps: dict name -> set of dependencies (names it depends on).
    Ties broken by lexicographic (byte) order of name.
    """
    # Build reverse adjacency: dep -> set of tasks that depend on it.
    dependents = {name: set() for name in deps}
    indegree = {}
    for name, ds in deps.items():
        indegree[name] = len(ds)
        for d in ds:
            dependents[d].add(name)

    heap = [name for name, deg in indegree.items() if deg == 0]
    heapq.heapify(heap)

    result = []
    while heap:
        name = heapq.heappop(heap)
        result.append(name)
        for nxt in dependents[name]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                heapq.heappush(heap, nxt)

    if len(result) != len(deps):
        return None
    return result


def solve(text):
    deps = parse_input(text)
    if not deps:
        return ""
    order = topo_sort(deps)
    if order is None:
        return "CYCLE\n"
    return "\n".join(order) + "\n"


def selftest():
    # Rule: simple chain.
    assert solve("build: compile test\ntest: compile\ncompile:\n") == (
        "compile\ntest\nbuild\n"
    )
    # Rule: cycle detection.
    assert solve("a: b\nb: a\n") == "CYCLE\n"
    # Rule: self-dependency is a cycle.
    assert solve("a: a\n") == "CYCLE\n"
    # Rule: empty input prints nothing.
    assert solve("") == ""
    # Rule: blank lines ignored.
    assert solve("\n\n  \n") == ""
    # Rule: dependency-only name is still a task.
    assert solve("a: b\n") == "b\na\n"
    # Rule: union of deps across multiple lines for same name.
    assert solve("a: b\na: c\n") == "b\nc\na\n"
    # Rule: lexicographic tie-breaking (byte order).
    assert solve("z:\na:\nm:\n") == "a\nm\nz\n"
    # Rule: multiple ready tasks interleaved.
    assert solve("c: a\nb:\na:\n") == "a\nb\nc\n"
    # Rule: task with no deps and no dependents.
    assert solve("solo:\n") == "solo\n"
    # Rule: diamond dependency.
    assert solve("d: b c\nb: a\nc: a\na:\n") == "a\nb\nc\nd\n"
    # Rule: cycle plus acyclic tasks -> still CYCLE.
    assert solve("a: b\nb: a\nc:\n") == "CYCLE\n"
    # Rule: names with digits and underscores.
    assert solve("t_1: t_0\nt_0:\n") == "t_0\nt_1\n"
    # Rule: parse_input handles no colon gracefully.
    parsed = parse_input("x\ny: x\n")
    assert parsed["x"] == set()
    assert parsed["y"] == {"x"}
    # Rule: topo_sort returns None on cycle.
    assert topo_sort({"a": {"b"}, "b": {"a"}}) is None
    # Rule: topo_sort returns order on acyclic.
    assert topo_sort({"a": {"b"}, "b": set()}) == ["b", "a"]


if __name__ == "__main__":
    data = sys.stdin.read()
    sys.stdout.write(solve(data))
