import sys


def merge_intervals(intervals):
    """Merge overlapping or adjacent closed integer intervals.

    intervals: iterable of (a, b) with a <= b.
    Returns a list of merged (a, b) sorted by start.
    """
    if not intervals:
        return []
    ivs = sorted(intervals)
    merged = [list(ivs[0])]
    for a, b in ivs[1:]:
        last = merged[-1]
        # Overlap or adjacent (touching on integers): last[1] + 1 >= a
        if a <= last[1] + 1:
            if b > last[1]:
                last[1] = b
        else:
            merged.append([a, b])
    return [(a, b) for a, b in merged]


def parse_and_merge(data):
    """Parse input text and return merged intervals."""
    tokens = data.split()
    if not tokens:
        return []
    n = int(tokens[0])
    intervals = []
    idx = 1
    for _ in range(n):
        a = int(tokens[idx])
        b = int(tokens[idx + 1])
        idx += 2
        intervals.append((a, b))
    return merge_intervals(intervals)


def format_output(merged):
    return "".join(f"{a} {b}\n" for a, b in merged)


def selftest():
    # Rule: empty input -> nothing
    assert merge_intervals([]) == []
    assert parse_and_merge("0\n") == []

    # Rule: single interval stays
    assert merge_intervals([(5, 7)]) == [(5, 7)]

    # Rule: overlapping intervals merge
    assert merge_intervals([(1, 3), (2, 6)]) == [(1, 6)]
    assert merge_intervals([(1, 10), (2, 3)]) == [(1, 10)]
    assert merge_intervals([(1, 5), (2, 6), (3, 7)]) == [(1, 7)]

    # Rule: adjacent intervals merge ([1,2] and [3,4] -> [1,4])
    assert merge_intervals([(1, 2), (3, 4)]) == [(1, 4)]

    # Rule: non-adjacent, non-overlapping do not merge ([1,2] and [4,5])
    assert merge_intervals([(1, 2), (4, 5)]) == [(1, 2), (4, 5)]

    # Rule: unsorted input -> output sorted by start
    assert merge_intervals([(8, 10), (1, 3), (2, 6)]) == [(1, 6), (8, 10)]
    assert merge_intervals([(5, 5), (1, 1)]) == [(1, 1), (5, 5)]

    # Rule: negative values
    assert merge_intervals([(-5, -3), (-2, 0)]) == [(-5, 0)]
    assert merge_intervals([(-10, -5), (-4, -1), (0, 2)]) == [(-10, 2)]
    assert merge_intervals([(-3, -1), (1, 2)]) == [(-3, -1), (1, 2)]

    # Rule: contained intervals
    assert merge_intervals([(1, 10), (3, 4), (5, 6)]) == [(1, 10)]

    # Rule: duplicate intervals
    assert merge_intervals([(1, 2), (1, 2)]) == [(1, 2)]

    # Rule: touching at a single point (overlap)
    assert merge_intervals([(1, 5), (5, 9)]) == [(1, 9)]

    # Rule: full pipeline with example 1
    data1 = "3\n1 3\n2 6\n8 10\n"
    assert parse_and_merge(data1) == [(1, 6), (8, 10)]
    assert format_output(parse_and_merge(data1)) == "1 6\n8 10\n"

    # Rule: full pipeline with example 2
    data2 = "2\n1 2\n3 4\n"
    assert parse_and_merge(data2) == [(1, 4)]
    assert format_output(parse_and_merge(data2)) == "1 4\n"

    # Rule: n = 0 prints nothing
    assert format_output(parse_and_merge("0\n")) == ""

    # Rule: large-ish chain merging
    chain = [(i, i + 1) for i in range(0, 100, 2)]
    assert merge_intervals(chain) == [(0, 99)]


def main():
    data = sys.stdin.read()
    merged = parse_and_merge(data)
    sys.stdout.write(format_output(merged))


if __name__ == "__main__":
    main()
