import sys


def merge_intervals(intervals):
    """Merge overlapping or adjacent closed integer intervals.

    intervals: iterable of (a, b) tuples with a <= b.
    Returns a list of merged (a, b) tuples sorted by start.
    """
    if not intervals:
        return []
    ordered = sorted(intervals)
    merged = [list(ordered[0])]
    for a, b in ordered[1:]:
        last = merged[-1]
        # Merge if overlapping or adjacent: next start <= last end + 1
        if a <= last[1] + 1:
            if b > last[1]:
                last[1] = b
        else:
            merged.append([a, b])
    return [(a, b) for a, b in merged]


def solve(data: str) -> str:
    lines = data.splitlines()
    # Find first line (skip possible blank leading lines? keep simple)
    idx = 0
    while idx < len(lines) and lines[idx].strip() == "":
        idx += 1
    if idx >= len(lines):
        return ""
    n = int(lines[idx].strip())
    idx += 1
    intervals = []
    for _ in range(n):
        while idx < len(lines) and lines[idx].strip() == "":
            idx += 1
        if idx >= len(lines):
            break
        a_str, b_str = lines[idx].split()
        idx += 1
        a, b = int(a_str), int(b_str)
        intervals.append((a, b))
    merged = merge_intervals(intervals)
    return "".join(f"{a} {b}\n" for a, b in merged)


def selftest():
    # Rule: n = 0 prints nothing
    assert solve("0\n") == ""
    assert merge_intervals([]) == []

    # Rule: overlapping intervals merge
    assert merge_intervals([(1, 3), (2, 6)]) == [(1, 6)]

    # Rule: adjacent intervals merge ([1,2] and [3,4] -> [1,4])
    assert merge_intervals([(1, 2), (3, 4)]) == [(1, 4)]

    # Rule: non-adjacent, non-overlapping intervals do not merge
    assert merge_intervals([(1, 2), (4, 5)]) == [(1, 2), (4, 5)]

    # Rule: output sorted by start
    assert merge_intervals([(8, 10), (1, 3)]) == [(1, 3), (8, 10)]

    # Rule: contained interval absorbed
    assert merge_intervals([(1, 10), (2, 3)]) == [(1, 10)]

    # Rule: negative values handled
    assert merge_intervals([(-5, -3), (-2, 0)]) == [(-5, 0)]
    assert merge_intervals([(-5, -3), (-1, 0)]) == [(-5, -3), (-1, 0)]

    # Rule: single interval
    assert merge_intervals([(5, 5)]) == [(5, 5)]

    # Rule: chain of merges
    assert merge_intervals([(1, 2), (3, 4), (5, 6)]) == [(1, 6)]

    # Rule: exact adjacency at single points
    assert merge_intervals([(1, 1), (2, 2)]) == [(1, 2)]

    # Example 1
    assert solve("3\n1 3\n2 6\n8 10\n") == "1 6\n8 10\n"

    # Example 2
    assert solve("2\n1 2\n3 4\n") == "1 4\n"

    # Edge: 32-bit extremes
    assert merge_intervals([(-2147483648, -2147483648),
                            (-2147483647, 2147483647)]) == [(-2147483648, 2147483647)]

    # Sorting stability / multiple groups
    assert merge_intervals([(10, 20), (1, 2), (3, 4), (15, 25)]) == [(1, 4), (10, 25)]


if __name__ == "__main__":
    data = sys.stdin.read()
    sys.stdout.write(solve(data))
