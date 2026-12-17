import sys


def merge_intervals(intervals):
    if not intervals:
        return []
    intervals = sorted(intervals, key=lambda x: (x[0], x[1]))
    merged = [list(intervals[0])]
    for a, b in intervals[1:]:
        last = merged[-1]
        if a <= last[1] + 1:
            if b > last[1]:
                last[1] = b
        else:
            merged.append([a, b])
    return [tuple(x) for x in merged]


def solve(data):
    lines = data.split('\n')
    idx = 0
    while idx < len(lines) and lines[idx].strip() == '':
        idx += 1
    if idx >= len(lines):
        return ''
    n = int(lines[idx].strip())
    idx += 1
    intervals = []
    for _ in range(n):
        while idx < len(lines) and lines[idx].strip() == '':
            idx += 1
        parts = lines[idx].split()
        idx += 1
        a, b = int(parts[0]), int(parts[1])
        intervals.append((a, b))
    result = merge_intervals(intervals)
    return '\n'.join(f"{a} {b}" for a, b in result)


def selftest():
    # Rule: n = 0 prints nothing
    assert solve("0\n") == ""
    # Rule: basic merge of overlapping intervals
    assert solve("3\n1 3\n2 6\n8 10\n") == "1 6\n8 10"
    # Rule: adjacent intervals merge (no integer between them)
    assert solve("2\n1 2\n3 4\n") == "1 4"
    # Rule: non-adjacent intervals do not merge
    assert solve("2\n1 2\n4 5\n") == "1 2\n4 5"
    # Rule: same start, sorted by start
    assert solve("2\n5 10\n1 3\n") == "1 3\n5 10"
    # Rule: nested interval
    assert solve("2\n1 10\n2 3\n") == "1 10"
    # Rule: negative values
    assert solve("2\n-5 -1\n-2 0\n") == "-5 0"
    # Rule: touching at single point merges
    assert solve("2\n1 5\n5 8\n") == "1 8"
    # Rule: completely separate
    assert solve("3\n-10 -5\n0 1\n10 20\n") == "-10 -5\n0 1\n10 20"
    # Rule: chain merge across many intervals
    assert solve("4\n1 2\n2 3\n3 4\n10 11\n") == "1 4\n10 11"
    # Rule: duplicate intervals
    assert solve("2\n1 5\n1 5\n") == "1 5"
    # Rule: single interval
    assert solve("1\n7 9\n") == "7 9"
    # Rule: merge_intervals directly on empty
    assert merge_intervals([]) == []
    # Rule: merge_intervals adjacency
    assert merge_intervals([(1, 2), (3, 4)]) == [(1, 4)]
    # Rule: merge_intervals non-adjacency
    assert merge_intervals([(1, 2), (4, 5)]) == [(1, 2), (4, 5)]
    # Rule: nested + adjacent chaining merges all into one (correct expected value)
    assert merge_intervals([(1, 5), (2, 3), (6, 7), (7, 9)]) == [(1, 9)]
    # Rule: nested interval alone
    assert merge_intervals([(1, 5), (2, 3)]) == [(1, 5)]


if __name__ == "__main__":
    selftest()
    data = sys.stdin.read()
    out = solve(data)
    if out:
        sys.stdout.write(out + "\n")
