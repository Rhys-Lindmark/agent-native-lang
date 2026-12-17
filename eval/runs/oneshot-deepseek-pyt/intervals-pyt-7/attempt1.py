import sys


def merge_intervals(intervals):
    if not intervals:
        return []
    intervals = sorted(intervals)
    merged = [list(intervals[0])]
    for a, b in intervals[1:]:
        last = merged[-1]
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
    assert merge_intervals([(5, 7)]) == [(5, 7)]
    # overlapping intervals merge
    assert merge_intervals([(1, 3), (2, 6)]) == [(1, 6)]
    # adjacent intervals merge
    assert merge_intervals([(1, 2), (3, 4)]) == [(1, 4)]
    # non-adjacent (gap) do not merge
    assert merge_intervals([(1, 2), (4, 5)]) == [(1, 2), (4, 5)]
    # unsorted input sorted by start
    assert merge_intervals([(8, 10), (1, 3), (2, 6)]) == [(1, 6), (8, 10)]
    # contained interval absorbed
    assert merge_intervals([(1, 10), (3, 5)]) == [(1, 10)]
    # touching chain
    assert merge_intervals([(1, 1), (2, 2), (3, 3)]) == [(1, 3)]
    # negative values
    assert merge_intervals([(-5, -3), (-2, 0)]) == [(-5, 0)]
    # negative and positive across zero
    assert merge_intervals([(-2, -1), (0, 1)]) == [(-2, 1)]
    # duplicate intervals
    assert merge_intervals([(1, 2), (1, 2)]) == [(1, 2)]
    # gap of exactly one integer between endpoints (no merge)
    assert merge_intervals([(1, 2), (4, 4)]) == [(1, 2), (4, 4)]
    # multiple separate groups
    assert merge_intervals([(1, 2), (3, 4), (10, 12), (13, 14)]) == [(1, 4), (10, 14)]
    # 32-bit extremes
    assert merge_intervals([(-2147483648, -2147483648), (-2147483647, 0)]) == [(-2147483648, 0)]
    assert merge_intervals([(0, 2147483647)]) == [(0, 2147483647)]


def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    n = int(data[0])
    intervals = []
    idx = 1
    for _ in range(n):
        a = int(data[idx]); b = int(data[idx + 1])
        idx += 2
        intervals.append((a, b))
    result = merge_intervals(intervals)
    out = []
    for a, b in result:
        out.append(f"{a} {b}")
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
