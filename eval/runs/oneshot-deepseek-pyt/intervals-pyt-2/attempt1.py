import sys


def merge_intervals(intervals):
    """Merge overlapping or adjacent closed integer intervals.

    Two intervals merge if they overlap or touch with no integer gap between
    them: [a,b] and [c,d] with a <= c merge iff c <= b + 1.
    Returns a new list sorted by start.
    """
    if not intervals:
        return []
    ordered = sorted(intervals, key=lambda p: (p[0], p[1]))
    merged = []
    cur_a, cur_b = ordered[0]
    for a, b in ordered[1:]:
        if a <= cur_b + 1:
            if b > cur_b:
                cur_b = b
        else:
            merged.append((cur_a, cur_b))
            cur_a, cur_b = a, b
    merged.append((cur_a, cur_b))
    return merged


def selftest():
    # Empty input
    assert merge_intervals([]) == []

    # Single interval
    assert merge_intervals([(5, 7)]) == [(5, 7)]

    # Overlapping intervals
    assert merge_intervals([(1, 3), (2, 6)]) == [(1, 6)]

    # Adjacent intervals merge (no integer between them)
    assert merge_intervals([(1, 2), (3, 4)]) == [(1, 4)]

    # Non-adjacent intervals do not merge
    assert merge_intervals([(1, 2), (4, 5)]) == [(1, 2), (4, 5)]

    # Nested interval
    assert merge_intervals([(1, 10), (3, 5)]) == [(1, 10)]

    # Interval contained at the end
    assert merge_intervals([(1, 10), (9, 10)]) == [(1, 10)]

    # Unsorted input
    assert merge_intervals([(8, 10), (1, 3), (2, 6)]) == [(1, 6), (8, 10)]

    # Negative values
    assert merge_intervals([(-5, -3), (-2, 0)]) == [(-5, 0)]
    assert merge_intervals([(-10, -8), (-5, -1)]) == [(-10, -8), (-5, -1)]

    # Duplicate intervals
    assert merge_intervals([(1, 2), (1, 2)]) == [(1, 2)]

    # Chained merging
    assert merge_intervals([(1, 1), (2, 2), (3, 3), (5, 5)]) == [(1, 3), (5, 5)]

    # Single points that are adjacent
    assert merge_intervals([(0, 0), (1, 1)]) == [(0, 1)]

    # Single points with a gap of one integer
    assert merge_intervals([(0, 0), (2, 2)]) == [(0, 0), (2, 2)]

    # Extreme 32-bit values
    assert merge_intervals([(-2147483648, -2147483648), (-2147483647, 2147483647)]) == [
        (-2147483648, 2147483647)
    ]

    # Large gap between extremes does not merge
    assert merge_intervals([(-2147483648, -2147483648), (2147483647, 2147483647)]) == [
        (-2147483648, -2147483648),
        (2147483647, 2147483647),
    ]


def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    n = int(data[0])
    intervals = []
    idx = 1
    for _ in range(n):
        a = int(data[idx])
        b = int(data[idx + 1])
        idx += 2
        intervals.append((a, b))
    merged = merge_intervals(intervals)
    out = "\n".join(f"{a} {b}" for a, b in merged)
    if out:
        sys.stdout.write(out + "\n")


if __name__ == "__main__":
    selftest()
    main()
