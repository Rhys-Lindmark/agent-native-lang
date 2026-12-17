import sys


def merge_intervals(intervals):
    if not intervals:
        return []
    intervals = sorted(intervals)
    merged = [list(intervals[0])]
    for a, b in intervals[1:]:
        last = merged[-1]
        # merge if overlapping or adjacent
        if a <= last[1] + 1:
            if b > last[1]:
                last[1] = b
        else:
            merged.append([a, b])
    return [(a, b) for a, b in merged]


def selftest():
    # empty input
    assert merge_intervals([]) == []
    # single interval
    assert merge_intervals([(1, 5)]) == [(1, 5)]
    # overlapping intervals
    assert merge_intervals([(1, 3), (2, 6)]) == [(1, 6)]
    # adjacent intervals merge
    assert merge_intervals([(1, 2), (3, 4)]) == [(1, 4)]
    # non-adjacent (gap of 1 integer) do not merge
    assert merge_intervals([(1, 2), (4, 5)]) == [(1, 2), (4, 5)]
    # unsorted input is sorted by start
    assert merge_intervals([(8, 10), (1, 3), (2, 6)]) == [(1, 6), (8, 10)]
    # contained interval
    assert merge_intervals([(1, 10), (3, 4)]) == [(1, 10)]
    # negative values
    assert merge_intervals([(-5, -3), (-2, 0)]) == [(-5, 0)]
    # duplicates
    assert merge_intervals([(1, 2), (1, 2)]) == [(1, 2)]
    # touching at a single point
    assert merge_intervals([(1, 2), (2, 3)]) == [(1, 3)]
    # chain merge
    assert merge_intervals([(1, 2), (3, 4), (5, 6)]) == [(1, 6)]
    # separate groups
    assert merge_intervals([(1, 2), (4, 5), (7, 8)]) == [(1, 2), (4, 5), (7, 8)]
    # 32-bit extremes
    assert merge_intervals([(-2147483648, -2147483647),
                            (-2147483646, 0)]) == [(-2147483648, 0)]
    assert merge_intervals([(2147483646, 2147483647),
                            (2147483645, 2147483646)]) == [(2147483645, 2147483647)]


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
    out = []
    for a, b in result:
        out.append(f"{a} {b}")
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    selftest()
    main()
