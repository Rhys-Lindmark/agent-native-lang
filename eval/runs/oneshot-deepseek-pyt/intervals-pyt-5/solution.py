import sys


def merge_intervals(intervals):
    """Merge overlapping or adjacent closed integer intervals.

    intervals: list of (a, b) tuples with a <= b.
    Returns list of merged (a, b) tuples sorted by start.
    """
    if not intervals:
        return []
    sorted_ivs = sorted(intervals, key=lambda x: (x[0], x[1]))
    merged = []
    cur_a, cur_b = sorted_ivs[0]
    for a, b in sorted_ivs[1:]:
        if a <= cur_b + 1:  # overlap or adjacent
            if b > cur_b:
                cur_b = b
        else:
            merged.append((cur_a, cur_b))
            cur_a, cur_b = a, b
    merged.append((cur_a, cur_b))
    return merged


def selftest():
    # Empty input -> empty output
    assert merge_intervals([]) == []

    # Single interval
    assert merge_intervals([(5, 7)]) == [(5, 7)]

    # Overlapping intervals
    assert merge_intervals([(1, 3), (2, 6)]) == [(1, 6)]

    # Adjacent intervals merge ([1,2] and [3,4] -> [1,4])
    assert merge_intervals([(1, 2), (3, 4)]) == [(1, 4)]

    # Non-adjacent do not merge ([1,2] and [4,5])
    assert merge_intervals([(1, 2), (4, 5)]) == [(1, 2), (4, 5)]

    # Unsorted input gets sorted by start
    assert merge_intervals([(8, 10), (1, 3)]) == [(1, 3), (8, 10)]

    # Contained interval
    assert merge_intervals([(1, 10), (3, 5)]) == [(1, 10)]

    # Touching at a single point
    assert merge_intervals([(1, 5), (5, 9)]) == [(1, 9)]

    # Negative values
    assert merge_intervals([(-5, -3), (-2, 0)]) == [(-5, 0)]
    assert merge_intervals([(-5, -3), (-1, 0)]) == [(-5, -3), (-1, 0)]

    # Chain of merges
    assert merge_intervals([(1, 2), (2, 3), (3, 4), (10, 11)]) == [(1, 4), (10, 11)]

    # Duplicate intervals
    assert merge_intervals([(1, 2), (1, 2)]) == [(1, 2)]

    # Example 1
    assert merge_intervals([(1, 3), (2, 6), (8, 10)]) == [(1, 6), (8, 10)]

    # Example 2
    assert merge_intervals([(1, 2), (3, 4)]) == [(1, 4)]

    # Large 32-bit boundary values
    assert merge_intervals([(-2147483648, -2147483647), (2147483646, 2147483647)]) == [
        (-2147483648, -2147483647),
        (2147483646, 2147483647),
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
    out = []
    for a, b in merged:
        out.append(f"{a} {b}")
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
