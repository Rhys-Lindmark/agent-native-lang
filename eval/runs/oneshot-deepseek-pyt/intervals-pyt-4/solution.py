import sys


def merge_intervals(intervals):
    """Merge overlapping or adjacent closed integer intervals.

    Two intervals [a,b] and [c,d] (with a <= c) merge iff c <= b + 1,
    since integers b and c are adjacent when c == b + 1.
    """
    if not intervals:
        return []
    intervals = sorted(intervals)
    merged = []
    cur_a, cur_b = intervals[0]
    for a, b in intervals[1:]:
        if a <= cur_b + 1:
            if b > cur_b:
                cur_b = b
        else:
            merged.append((cur_a, cur_b))
            cur_a, cur_b = a, b
    merged.append((cur_a, cur_b))
    return merged


def selftest():
    # Rule: empty input -> empty output
    assert merge_intervals([]) == []

    # Rule: single interval unchanged
    assert merge_intervals([(5, 7)]) == [(5, 7)]

    # Rule: overlapping intervals merge
    assert merge_intervals([(1, 3), (2, 6)]) == [(1, 6)]

    # Rule: adjacent intervals merge ([1,2] and [3,4] -> [1,4])
    assert merge_intervals([(1, 2), (3, 4)]) == [(1, 4)]

    # Rule: non-adjacent intervals do not merge ([1,2] and [4,5])
    assert merge_intervals([(1, 2), (4, 5)]) == [(1, 2), (4, 5)]

    # Rule: output sorted by start, regardless of input order
    assert merge_intervals([(8, 10), (1, 3), (2, 6)]) == [(1, 6), (8, 10)]

    # Rule: contained interval absorbed
    assert merge_intervals([(1, 10), (3, 4)]) == [(1, 10)]

    # Rule: negative values handled
    assert merge_intervals([(-5, -3), (-2, 0)]) == [(-5, 0)]
    assert merge_intervals([(-5, -3), (-1, 0)]) == [(-5, -3), (-1, 0)]

    # Rule: chain merging through adjacency
    assert merge_intervals([(1, 2), (3, 4), (5, 6)]) == [(1, 6)]

    # Rule: duplicate intervals
    assert merge_intervals([(1, 2), (1, 2)]) == [(1, 2)]

    # Rule: touching at a single point
    assert merge_intervals([(1, 5), (5, 9)]) == [(1, 9)]

    # Rule: 32-bit boundary values
    assert merge_intervals([(-2147483648, -2147483647),
                            (-2147483646, 0),
                            (2147483646, 2147483647)]) == [
        (-2147483648, 0), (2147483646, 2147483647)]

    # Rule: full example 1
    assert merge_intervals([(1, 3), (2, 6), (8, 10)]) == [(1, 6), (8, 10)]

    # Rule: full example 2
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
    result = merge_intervals(intervals)
    out = "\n".join(f"{a} {b}" for a, b in result)
    if out:
        sys.stdout.write(out + "\n")


if __name__ == "__main__":
    selftest()
    main()
