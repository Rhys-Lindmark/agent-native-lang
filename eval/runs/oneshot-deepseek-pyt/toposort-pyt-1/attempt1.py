import sys
import heapq


def parse(lines):
    """Parse input lines into (tasks set, deps dict)."""
    tasks = set()
    deps = {}
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if ':' not in line:
            # treat as task with no deps? Task says lines of form name: ...
            # Be lenient: treat whole line as name with no deps.
            name = line
            dep_list = []
        else:
            name, _, rest = line.partition(':')
            name = name.strip()
            dep_list = rest.split()
        tasks.add(name)
        for d in dep_list:
            tasks.add(d)
        if name not in deps:
            deps[name] = set()
        deps[name].update(dep_list)
    for t in tasks:
        deps.setdefault(t, set())
    return tasks, deps


def order(tasks, deps):
    """Return list in dependency order, or 'CYCLE'."""
    # Kahn's algorithm with min-heap on names.
    # Edge: dep -> task (task depends on dep, so dep must come first)
    indeg = {t: 0 for t in tasks}
    # reverse adjacency: for each dep, list of tasks depending on it
    rdeps = {t: [] for t in tasks}
    for t in tasks:
        for d in deps[t]:
            # d must come before t
            rdeps[d].append(t)
            indeg[t] += 1
    heap = [t for t in tasks if indeg[t] == 0]
    heapq.heapify(heap)
    result = []
    while heap:
        cur = heapq.heappop(heap)
        result.append(cur)
        for nxt in rdeps[cur]:
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                heapq.heappush(heap, nxt)
    if len(result) != len(tasks):
        return 'CYCLE'
    return result


def solve(text):
    lines = text.splitlines()
    tasks, deps = parse(lines)
    if not tasks:
        return ''
    res = order(tasks, deps)
    if res == 'CYCLE':
        return 'CYCLE'
    return '\n'.join(res)


def selftest():
    # Example 1
    inp = "build: compile test\ntest: compile\ncompile:\n"
    assert solve(inp) == "compile\ntest\nbuild"

    # Example 2: cycle
    assert solve("a: b\nb: a\n") == "CYCLE"

    # Empty input
    assert solve("") == ""
    assert solve("\n\n  \n") == ""

    # Self dependency
    assert solve("a: a\n") == "CYCLE"

    # Union of dependencies across multiple lines
    inp = "a: b\nc: d\na: d\n"
    # deps: a->{b,d}, c->{d}, b->{}, d->{}
    out = solve(inp)
    assert out != "CYCLE"
    lines = out.split('\n')
    assert set(lines) == {'a', 'b', 'c', 'd'}
    assert len(lines) == 4
    pos = {n: i for i, n in enumerate(lines)}
    assert pos['b'] < pos['a']
    assert pos['d'] < pos['a']
    assert pos['d'] < pos['c']

    # Lexicographic tie-break: b and c both ready after a
    inp = "z: a\nb:\nc:\n"
    out = solve(inp)
    assert out == "a\nb\nc\nz"

    # Name appearing only as dependency
    inp = "x: y\n"
    out = solve(inp)
    assert out == "y\nx"

    # Chain
    inp = "c: b\nb: a\na:\n"
    assert solve(inp) == "a\nb\nc"

    # Diamond
    inp = "d: b c\nb: a\nc: a\na:\n"
    out = solve(inp)
    lines = out.split('\n')
    assert lines[0] == 'a'
    assert lines[-1] == 'd'
    assert set(lines) == {'a', 'b', 'c', 'd'}

    # Cycle not involving all nodes
    inp = "a: b\nb: a\nc:\n"
    assert solve(inp) == "CYCLE"

    # Lexicographic by byte value: uppercase before lowercase
    inp = "Z:\na:\n"
    out = solve(inp)
    assert out == "Z\na"

    # Digits and underscores
    inp = "t_1: t_0\nt_0:\n"
    assert solve(inp) == "t_0\nt_1"

    # Whitespace handling
    inp = "  a :  b   c  \n b: \n c: \n"
    out = solve(inp)
    assert out == "b\nc\na"

    # Multiple spaces / tabs in dep list
    inp = "a:\tb\tc\nb:\nc:\n"
    out = solve(inp)
    assert out == "b\nc\na"


if __name__ == "__main__":
    data = sys.stdin.read()
    result = solve(data)
    if result:
        sys.stdout.write(result + '\n')
