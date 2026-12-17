import sys


def merge_intervals(intervals):
    """Merge overlapping or adjacent closed integer intervals.

    Two intervals [a,b] and [c,d] (a<=b, c<=d) merge if they overlap or are
    adjacent on the integers, i.e. if c <= b + 1 (assuming a <= c).
    Returns a list of merged intervals sorted by start.
    """
    if not intervals:
        return []

    # Sort by start, then by end.
    ordered = sorted(intervals, key=lambda iv: (iv[0], iv[1]))

    merged = []
    cur_start, cur_end = ordered[0]

    for start, end in ordered[1:]:
        if start <= cur_end + 1:
            # Overlap or adjacency: extend current interval.
            if end > cur_end:
                cur_end = end
        else:
            merged.append((cur_start, cur_end))
            cur_start, cur_end = start, end

    merged.append((cur_start, cur_end))
    return merged


def selftest():
    # Rule: empty input yields empty output.
    assert merge_intervals([]) == []

    # Rule: a single interval stays as is.
    assert merge_intervals([(5, 7)]) == [(5, 7)]

    # Rule: overlapping intervals merge.
    assert merge_intervals([(1, 3), (2, 6)]) == [(1, 6)]

    # Rule: intervals contained in another merge into the larger one.
    assert merge_intervals([(1, 10), (2, 3)]) == [(1, 10)]

    # Rule: adjacent intervals on integers merge ([1,2] and [3,4] -> [1,4]).
    assert merge_intervals([(1, 2), (3, 4)]) == [(1, 4)]

    # Rule: non-adjacent intervals do not merge ([1,2] and [4,5] stay separate).
    assert merge_intervals([(1, 2), (4, 5)]) == [(1, 2), (4, 5)]

    # Rule: touching intervals merge (share an endpoint).
    assert merge_intervals([(1, 3), (3, 5)]) == [(1, 5)]

    # Rule: output is sorted by start regardless of input order.
    assert merge_intervals([(8, 10), (1, 3), (2, 6)]) == [(1, 6), (8, 10)]

    # Rule: negative values are handled.
    assert merge_intervals([(-5, -3), (-2, 0)]) == [(-5, 0)]
    assert merge_intervals([(-5, -3), (-1, 0)]) == [(-5, -3), (-1, 0)]

    # Rule: chain merging across many intervals.
    assert merge_intervals([(1, 2), (3, 4), (5, 6)]) == [(1, 6)]

    # Rule: single-point intervals adjacent merge.
    assert merge_intervals([(1, 1), (2, 2)]) == [(1, 2)]
    assert merge_intervals([(1, 1), (3, 3)]) == [(1, 1), (3, 3)]

    # Rule: duplicates merge.
    assert merge_intervals([(1, 5), (1, 5)]) == [(1, 5)]

    # Rule: 32-bit extremes handled.
    assert merge_intervals([(-2147483648, -2147483647),
                            (-2147483646, 2147483647)]) == [(-2147483648, 2147483647)]

    # Rule: large-ish input works (basic sanity).
    big = [(i * 2, i * 2 + 1) for i in range(1000)]
    res = merge_intervals(big)
    assert res == [(0, 1999)]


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
    selftest()
    main()
