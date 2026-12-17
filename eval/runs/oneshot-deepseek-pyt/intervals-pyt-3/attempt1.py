import sys


def merge_intervals(intervals):
    """Merge overlapping or adjacent closed integer intervals.
    Returns a list of merged intervals sorted by start."""
    if not intervals:
        return []
    sorted_iv = sorted(intervals, key=lambda x: (x[0], x[1]))
    merged = []
    cur_a, cur_b = sorted_iv[0]
    for a, b in sorted_iv[1:]:
        # Adjacent or overlapping if a <= cur_b + 1
        if a <= cur_b + 1:
            if b > cur_b:
                cur_b = b
        else:
            merged.append((cur_a, cur_b))
            cur_a, cur_b = a, b
    merged.append((cur_a, cur_b))
    return merged


def format_intervals(intervals):
    return "\n".join(f"{a} {b}" for a, b in intervals)


def selftest():
    # Rule: empty input yields nothing
    assert merge_intervals([]) == []
    assert format_intervals(merge_intervals([])) == ""

    # Rule: single interval unchanged
    assert merge_intervals([(1, 3)]) == [(1, 3)]

    # Rule: overlapping intervals merge
    assert merge_intervals([(1, 3), (2, 6)]) == [(1, 6)]

    # Rule: adjacent intervals merge ([1,2] and [3,4] -> [1,4])
    assert merge_intervals([(1, 2), (3, 4)]) == [(1, 4)]

    # Rule: non-adjacent, non-overlapping stay separate ([1,2] and [4,5])
    assert merge_intervals([(1, 2), (4, 5)]) == [(1, 2), (4, 5)]

    # Rule: contained interval absorbed
    assert merge_intervals([(1, 10), (2, 3)]) == [(1, 10)]

    # Rule: sorted output by start
    assert merge_intervals([(8, 10), (1, 3), (2, 6)]) == [(1, 6), (8, 10)]

    # Rule: unsorted input handled
    assert merge_intervals([(5, 7), (1, 2), (3, 4)]) == [(1, 7)]

    # Rule: negative values
    assert merge_intervals([(-5, -3), (-2, 0)]) == [(-5, 0)]
    assert merge_intervals([(-5, -3), (-1, 0)]) == [(-5, -3), (-1, 0)]

    # Rule: touching exactly at one point merges
    assert merge_intervals([(1, 5), (5, 8)]) == [(1, 8)]

    # Rule: output formatting
    assert format_intervals([(1, 6), (8, 10)]) == "1 6\n8 10"

    # Rule: full example 1
    assert merge_intervals([(1, 3), (2, 6), (8, 10)]) == [(1, 6), (8, 10)]

    # Rule: full example 2
    assert merge_intervals([(1, 2), (3, 4)]) == [(1, 4)]

    # Rule: large boundary values fit in 32-bit signed
    assert merge_intervals([(-2147483648, -2147483648), (-2147483647, 2147483647)]) == \
        [(-2147483648, 2147483647)]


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
    out = format_intervals(merged)
    if out:
        sys.stdout.write(out + "\n")


if __name__ == "__main__":
    selftest()
    main()
