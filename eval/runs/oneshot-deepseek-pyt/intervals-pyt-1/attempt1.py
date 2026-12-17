import sys


def merge_intervals(intervals):
    """Merge closed integer intervals that overlap or are adjacent."""
    if not intervals:
        return []
    intervals = sorted(intervals)
    merged = []
    cur_a, cur_b = intervals[0]
    for a, b in intervals[1:]:
        # Overlap or adjacency: a <= cur_b + 1 means no integer gap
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
    assert merge_intervals([(5, 5)]) == [(5, 5)]
    # Overlapping intervals
    assert merge_intervals([(1, 3), (2, 6)]) == [(1, 6)]
    # Adjacent intervals merge
    assert merge_intervals([(1, 2), (3, 4)]) == [(1, 4)]
    # Non-adjacent (gap of one integer) do not merge
    assert merge_intervals([(1, 2), (4, 5)]) == [(1, 2), (4, 5)]
    # Gap of exactly one missing integer: [1,2] and [4,5] -> integer 3 missing
    assert merge_intervals([(1, 1), (3, 3)]) == [(1, 1), (3, 3)]
    # [1,1] and [2,2] are adjacent -> merge
    assert merge_intervals([(1, 1), (2, 2)]) == [(1, 2)]
    # Nested intervals
    assert merge_intervals([(1, 10), (2, 3), (4, 5)]) == [(1, 10)]
    # Unsorted input
    assert merge_intervals([(8, 10), (1, 3), (2, 6)]) == [(1, 6), (8, 10)]
    # Negative values
    assert merge_intervals([(-5, -3), (-2, 0)]) == [(-5, 0)]
    assert merge_intervals([(-5, -3), (-1, 0)]) == [(-5, -3), (-1, 0)]
    # Duplicate intervals
    assert merge_intervals([(1, 2), (1, 2)]) == [(1, 2)]
    # Touching at boundary (overlap at single point)
    assert merge_intervals([(1, 5), (5, 8)]) == [(1, 8)]
    # Large values (32-bit)
    assert merge_intervals([(-2147483648, 0), (1, 2147483647)]) == [
        (-2147483648, 2147483647)
    ]
    # Multiple separate groups
    assert merge_intervals([(1, 2), (4, 5), (10, 12), (11, 13)]) == [
        (1, 2),
        (4, 5),
        (10, 13),
    ]
    # Example 1
    assert merge_intervals([(1, 3), (2, 6), (8, 10)]) == [(1, 6), (8, 10)]
    # Example 2
    assert merge_intervals([(1, 2), (3, 4)]) == [(1, 4)]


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
    out = []
    for a, b in merged:
        out.append(f"{a} {b}")
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
