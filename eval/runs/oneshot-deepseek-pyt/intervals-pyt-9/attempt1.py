import sys


def merge_intervals(intervals):
    """
    Merge overlapping or adjacent closed integer intervals.
    Returns a new list of merged intervals sorted by start.
    """
    if not intervals:
        return []

    # Sort by start, then by end
    sorted_intervals = sorted(intervals, key=lambda x: (x[0], x[1]))

    merged = []
    cur_start, cur_end = sorted_intervals[0]

    for start, end in sorted_intervals[1:]:
        # Merge if overlapping or adjacent on integers:
        # next interval starts at or before cur_end + 1
        if start <= cur_end + 1:
            if end > cur_end:
                cur_end = end
        else:
            merged.append((cur_start, cur_end))
            cur_start, cur_end = start, end

    merged.append((cur_start, cur_end))
    return merged


def selftest():
    # Rule: empty input -> empty output
    assert merge_intervals([]) == []

    # Rule: single interval unchanged
    assert merge_intervals([(5, 7)]) == [(5, 7)]

    # Rule: overlapping intervals merge
    assert merge_intervals([(1, 3), (2, 6)]) == [(1, 6)]

    # Rule: adjacent intervals merge (no integer between)
    assert merge_intervals([(1, 2), (3, 4)]) == [(1, 4)]

    # Rule: non-adjacent intervals do not merge
    assert merge_intervals([(1, 2), (4, 5)]) == [(1, 2), (4, 5)]

    # Rule: contained interval merges without extending
    assert merge_intervals([(1, 10), (3, 5)]) == [(1, 10)]

    # Rule: output sorted by start
    assert merge_intervals([(10, 12), (1, 2)]) == [(1, 2), (10, 12)]

    # Rule: chain merging
    assert merge_intervals([(1, 2), (3, 4), (5, 6)]) == [(1, 6)]

    # Rule: negative values work
    assert merge_intervals([(-5, -3), (-2, 0)]) == [(-5, 0)]

    # Rule: touching at a single point merges
    assert merge_intervals([(1, 5), (5, 8)]) == [(1, 8)]

    # Rule: example 1
    assert merge_intervals([(1, 3), (2, 6), (8, 10)]) == [(1, 6), (8, 10)]

    # Rule: example 2
    assert merge_intervals([(1, 2), (3, 4)]) == [(1, 4)]

    # Rule: duplicates merge
    assert merge_intervals([(1, 2), (1, 2)]) == [(1, 2)]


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
    out_lines = [f"{a} {b}" for a, b in merged]
    if out_lines:
        sys.stdout.write("\n".join(out_lines) + "\n")


if __name__ == "__main__":
    selftest()
    main()
