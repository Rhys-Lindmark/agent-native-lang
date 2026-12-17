import sys


def merge_intervals(intervals):
    """Merge closed integer intervals that overlap or are adjacent.

    intervals: list of (a, b) with a <= b.
    Returns list of merged (a, b) sorted by start.
    """
    if not intervals:
        return []
    ivs = sorted(intervals)
    merged = []
    cur_a, cur_b = ivs[0]
    for a, b in ivs[1:]:
        if a <= cur_b + 1:  # overlap or adjacent (no integer gap)
            if b > cur_b:
                cur_b = b
        else:
            merged.append((cur_a, cur_b))
            cur_a, cur_b = a, b
    merged.append((cur_a, cur_b))
    return merged


def solve(data):
    """Parse input string, return output string."""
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
    return "".join(f"{a} {b}\n" for a, b in merged)


def selftest():
    # Rule: n=0 -> empty output
    assert merge_intervals([]) == []
    assert solve("0\n") == ""

    # Rule: single interval
    assert merge_intervals([(5, 5)]) == [(5, 5)]
    assert solve("1\n5 5\n") == "5 5\n"

    # Rule: overlapping intervals merge
    assert merge_intervals([(1, 3), (2, 6)]) == [(1, 6)]

    # Rule: adjacent intervals merge ([1,2] and [3,4] -> [1,4])
    assert merge_intervals([(1, 2), (3, 4)]) == [(1, 4)]

    # Rule: non-adjacent, non-overlapping intervals don't merge
    assert merge_intervals([(1, 2), (4, 5)]) == [(1, 2), (4, 5)]

    # Example 1
    assert solve("3\n1 3\n2 6\n8 10\n") == "1 6\n8 10\n"

    # Example 2
    assert solve("2\n1 2\n3 4\n") == "1 4\n"

    # Rule: output sorted by start even if input unsorted
    assert merge_intervals([(8, 10), (1, 3), (2, 6)]) == [(1, 6), (8, 10)]

    # Rule: contained interval swallowed
    assert merge_intervals([(1, 10), (2, 3)]) == [(1, 10)]

    # Rule: negative values
    assert merge_intervals([(-5, -3), (-2, 0)]) == [(-5, 0)]
    assert merge_intervals([(-5, -3), (-1, 0)]) == [(-5, -3), (-1, 0)]

    # Rule: touching at single point merges
    assert merge_intervals([(1, 5), (5, 9)]) == [(1, 9)]

    # Rule: chain merging
    assert merge_intervals([(1, 2), (3, 4), (5, 6)]) == [(1, 6)]

    # Rule: 32-bit extremes
    assert merge_intervals([(-2147483648, 0), (1, 2147483647)]) == [
        (-2147483648, 2147483647)
    ]

    # Rule: duplicate intervals
    assert merge_intervals([(1, 3), (1, 3)]) == [(1, 3)]

    # Rule: many separate
    assert merge_intervals([(1, 1), (3, 3), (5, 5)]) == [(1, 1), (3, 3), (5, 5)]


if __name__ == "__main__":
    selftest()
    data = sys.stdin.read()
    sys.stdout.write(solve(data))
