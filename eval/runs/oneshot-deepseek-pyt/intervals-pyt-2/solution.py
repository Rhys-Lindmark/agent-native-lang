import sys


def merge_intervals(intervals):
    if not intervals:
        return []
    intervals = sorted(intervals)
    merged = []
    cur_start, cur_end = intervals[0]
    for start, end in intervals[1:]:
        if start <= cur_end + 1:  # overlap or adjacent
            if end > cur_end:
                cur_end = end
        else:
            merged.append((cur_start, cur_end))
            cur_start, cur_end = start, end
    merged.append((cur_start, cur_end))
    return merged


def selftest():
    # Basic example
    assert merge_intervals([(1, 3), (2, 6), (8, 10)]) == [(1, 6), (8, 10)]
    # Adjacent merge
    assert merge_intervals([(1, 2), (3, 4)]) == [(1, 4)]
    # Non-adjacent gap
    assert merge_intervals([(1, 2), (4, 5)]) == [(1, 2), (4, 5)]
    # Empty
    assert merge_intervals([]) == []
    # Single
    assert merge_intervals([(5, 7)]) == [(5, 7)]
    # Nested
    assert merge_intervals([(1, 10), (2, 3)]) == [(1, 10)]
    # Same start
    assert merge_intervals([(1, 5), (1, 3)]) == [(1, 5)]
    # Negative values
    assert merge_intervals([(-5, -3), (-2, 0)]) == [(-5, 0)]
    # Negative adjacent
    assert merge_intervals([(-3, -2), (-1, 0)]) == [(-3, 0)]
    # Unsorted input
    assert merge_intervals([(8, 10), (1, 3), (2, 6)]) == [(1, 6), (8, 10)]
    # Chain merge
    assert merge_intervals([(1, 2), (3, 4), (5, 6)]) == [(1, 6)]
    # Gap of exactly one integer
    assert merge_intervals([(1, 2), (4, 4)]) == [(1, 2), (4, 4)]
    # Touching at a point
    assert merge_intervals([(1, 5), (5, 9)]) == [(1, 9)]
    # Large values
    assert merge_intervals([(-2147483648, 0), (1, 2147483647)]) == [(-2147483648, 2147483647)]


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
