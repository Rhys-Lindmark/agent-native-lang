import sys


def merge_intervals(intervals):
    if not intervals:
        return []
    intervals = sorted(intervals)
    merged = []
    cur_start, cur_end = intervals[0]
    for a, b in intervals[1:]:
        if a <= cur_end + 1:
            if b > cur_end:
                cur_end = b
        else:
            merged.append((cur_start, cur_end))
            cur_start, cur_end = a, b
    merged.append((cur_start, cur_end))
    return merged


def selftest():
    # Rule: empty input yields empty output
    assert merge_intervals([]) == []

    # Rule: single interval unchanged
    assert merge_intervals([(1, 3)]) == [(1, 3)]

    # Rule: overlapping intervals merge
    assert merge_intervals([(1, 3), (2, 6)]) == [(1, 6)]

    # Rule: adjacent intervals merge ([1,2] and [3,4] -> [1,4])
    assert merge_intervals([(1, 2), (3, 4)]) == [(1, 4)]

    # Rule: non-adjacent intervals do not merge ([1,2] and [4,5])
    assert merge_intervals([(1, 2), (4, 5)]) == [(1, 2), (4, 5)]

    # Rule: contained interval is absorbed
    assert merge_intervals([(1, 10), (2, 3)]) == [(1, 10)]

    # Rule: unsorted input sorted by start in output
    assert merge_intervals([(8, 10), (1, 3), (2, 6)]) == [(1, 6), (8, 10)]

    # Rule: negative values handled
    assert merge_intervals([(-5, -2), (-1, 3)]) == [(-5, 3)]
    assert merge_intervals([(-10, -5), (-2, 0)]) == [(-10, -5), (-2, 0)]

    # Rule: chain merging
    assert merge_intervals([(1, 2), (3, 4), (5, 6)]) == [(1, 6)]

    # Rule: duplicates
    assert merge_intervals([(1, 5), (1, 5)]) == [(1, 5)]

    # Rule: touching at a point merges
    assert merge_intervals([(1, 5), (5, 9)]) == [(1, 9)]

    # Rule: 32-bit extremes
    assert merge_intervals([(-2147483648, -2147483648)]) == [(-2147483648, -2147483648)]
    assert merge_intervals([(2147483647, 2147483647)]) == [(2147483647, 2147483647)]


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
