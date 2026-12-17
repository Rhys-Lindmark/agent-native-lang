import sys


def merge_intervals(intervals):
    """Merge overlapping or adjacent closed integer intervals.

    Two intervals [a, b] and [c, d] (with a <= c) merge if c <= b + 1,
    i.e. they overlap or are adjacent on the integers.
    """
    if not intervals:
        return []
    intervals = sorted(intervals)
    merged = [list(intervals[0])]
    for a, b in intervals[1:]:
        last = merged[-1]
        if a <= last[1] + 1:
            if b > last[1]:
                last[1] = b
        else:
            merged.append([a, b])
    return merged


def solve(data):
    """Parse input text and return output text."""
    tokens = data.split()
    if not tokens:
        return ""
    idx = 0
    n = int(tokens[idx]); idx += 1
    intervals = []
    for _ in range(n):
        a = int(tokens[idx]); b = int(tokens[idx + 1]); idx += 2
        intervals.append((a, b))
    merged = merge_intervals(intervals)
    lines = [f"{a} {b}" for a, b in merged]
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def selftest():
    # Rule: empty input -> no output
    assert merge_intervals([]) == []
    assert solve("0\n") == ""

    # Rule: single interval unchanged
    assert merge_intervals([(5, 7)]) == [[5, 7]]

    # Rule: overlapping intervals merge
    assert merge_intervals([(1, 3), (2, 6)]) == [[1, 6]]

    # Rule: adjacent intervals merge ([1,2] and [3,4] -> [1,4])
    assert merge_intervals([(1, 2), (3, 4)]) == [[1, 4]]

    # Rule: gap of one integer does NOT merge ([1,2] and [4,5])
    assert merge_intervals([(1, 2), (4, 5)]) == [[1, 2], [4, 5]]

    # Rule: containment
    assert merge_intervals([(1, 10), (2, 3)]) == [[1, 10]]

    # Rule: nested at boundary
    assert merge_intervals([(1, 5), (5, 5)]) == [[1, 5]]

    # Rule: unsorted input must be sorted by start
    assert merge_intervals([(8, 10), (1, 3), (2, 6)]) == [[1, 6], [8, 10]]

    # Rule: negative values
    assert merge_intervals([(-5, -3), (-2, 0)]) == [[-5, 0]]
    assert merge_intervals([(-5, -3), (-1, 0)]) == [[-5, -3], [-1, 0]]

    # Rule: full example 1
    assert solve("3\n1 3\n2 6\n8 10\n") == "1 6\n8 10\n"

    # Rule: full example 2
    assert solve("2\n1 2\n3 4\n") == "1 4\n"

    # Rule: chain merging through adjacency
    assert merge_intervals([(1, 1), (2, 2), (3, 3)]) == [[1, 3]]

    # Rule: 32-bit extremes
    assert merge_intervals([(-2147483648, -2147483648),
                            (-2147483647, 2147483647)]) == [[-2147483648, 2147483647]]

    # Rule: duplicate intervals
    assert merge_intervals([(1, 2), (1, 2)]) == [[1, 2]]


if __name__ == "__main__":
    data = sys.stdin.read()
    sys.stdout.write(solve(data))
