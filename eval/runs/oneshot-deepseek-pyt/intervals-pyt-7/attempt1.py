import sys


def merge_intervals(intervals):
    if not intervals:
        return []
    intervals = sorted(intervals)
    merged = []
    cur_start, cur_end = intervals[0]
    for start, end in intervals[1:]:
        if start <= cur_end + 1:
            if end > cur_end:
                cur_end = end
        else:
            merged.append((cur_start, cur_end))
            cur_start, cur_end = start, end
    merged.append((cur_start, cur_end))
    return merged


def solve(data):
    lines = data.split()
    if not lines:
        return ""
    idx = 0
    n = int(lines[idx]); idx += 1
    intervals = []
    for _ in range(n):
        a = int(lines[idx]); b = int(lines[idx + 1]); idx += 2
        intervals.append((a, b))
    merged = merge_intervals(intervals)
    return "\n".join(f"{a} {b}" for a, b in merged)


def selftest():
    # Rule: empty input -> nothing
    assert merge_intervals([]) == []
    # Rule: single interval
    assert merge_intervals([(1, 3)]) == [(1, 3)]
    # Rule: overlapping intervals merge
    assert merge_intervals([(1, 3), (2, 6)]) == [(1, 6)]
    # Rule: adjacent intervals merge (no integer between)
    assert merge_intervals([(1, 2), (3, 4)]) == [(1, 4)]
    # Rule: non-adjacent intervals do not merge
    assert merge_intervals([(1, 2), (4, 5)]) == [(1, 2), (4, 5)]
    # Rule: contained interval absorbed
    assert merge_intervals([(1, 10), (2, 3)]) == [(1, 10)]
    # Rule: output sorted by start
    assert merge_intervals([(8, 10), (1, 3), (2, 6)]) == [(1, 6), (8, 10)]
    # Rule: negatives
    assert merge_intervals([(-5, -3), (-2, 0)]) == [(-5, 0)]
    assert merge_intervals([(-5, -3), (-1, 0)]) == [(-5, -3), (-1, 0)]
    # Rule: duplicates
    assert merge_intervals([(1, 2), (1, 2)]) == [(1, 2)]
    # Rule: touching at a point
    assert merge_intervals([(1, 5), (5, 8)]) == [(1, 8)]
    # Rule: 32-bit extremes
    assert merge_intervals([(-2147483648, -2147483647),
                            (-2147483646, 2147483647)]) == [(-2147483648, 2147483647)]
    # End-to-end solve
    assert solve("3\n1 3\n2 6\n8 10\n") == "1 6\n8 10"
    assert solve("2\n1 2\n3 4\n") == "1 4"
    assert solve("0\n") == ""
    assert solve("1\n-5 -5\n") == "-5 -5"


if __name__ == "__main__":
    selftest()
    data = sys.stdin.read()
    out = solve(data)
    if out:
        sys.stdout.write(out + "\n")
