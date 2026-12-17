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


def solve(data):
    lines = data.split()
    if not lines:
        return ""
    n = int(lines[0])
    intervals = []
    idx = 1
    for _ in range(n):
        a = int(lines[idx]); b = int(lines[idx + 1])
        idx += 2
        intervals.append((a, b))
    merged = merge_intervals(intervals)
    return "".join(f"{a} {b}\n" for a, b in merged)


def selftest():
    # rule: empty input -> empty output
    assert merge_intervals([]) == []
    assert solve("0\n") == ""

    # rule: single interval
    assert merge_intervals([(5, 7)]) == [(5, 7)]

    # rule: overlapping intervals merge
    assert merge_intervals([(1, 3), (2, 6)]) == [(1, 6)]

    # rule: adjacent intervals merge
    assert merge_intervals([(1, 2), (3, 4)]) == [(1, 4)]

    # rule: non-adjacent (gap of one integer) do not merge
    assert merge_intervals([(1, 2), (4, 5)]) == [(1, 2), (4, 5)]

    # rule: unsorted input sorted by start
    assert merge_intervals([(8, 10), (1, 3), (2, 6)]) == [(1, 6), (8, 10)]

    # rule: nested intervals
    assert merge_intervals([(1, 10), (2, 3)]) == [(1, 10)]

    # rule: same start, different end
    assert merge_intervals([(1, 2), (1, 5)]) == [(1, 5)]

    # rule: negative values
    assert merge_intervals([(-5, -3), (-2, 0)]) == [(-5, 0)]
    assert merge_intervals([(-5, -3), (-1, 0)]) == [(-5, -3), (-1, 0)]

    # rule: touching at a single point
    assert merge_intervals([(1, 5), (5, 8)]) == [(1, 8)]

    # rule: example 1
    assert solve("3\n1 3\n2 6\n8 10\n") == "1 6\n8 10\n"

    # rule: example 2
    assert solve("2\n1 2\n3 4\n") == "1 4\n"

    # rule: output format one per line
    assert solve("2\n1 1\n10 10\n") == "1 1\n10 10\n"


if __name__ == "__main__":
    selftest()
    data = sys.stdin.read()
    sys.stdout.write(solve(data))
