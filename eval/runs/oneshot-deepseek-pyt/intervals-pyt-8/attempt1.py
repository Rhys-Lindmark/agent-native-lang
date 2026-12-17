import sys


def merge_intervals(intervals):
    """Merge overlapping or adjacent closed integer intervals.

    Returns a new list of merged intervals sorted by start.
    """
    if not intervals:
        return []

    ordered = sorted(intervals)
    merged = [list(ordered[0])]

    for start, end in ordered[1:]:
        last = merged[-1]
        if start <= last[1] + 1:
            if end > last[1]:
                last[1] = end
        else:
            merged.append([start, end])

    return merged


def solve(data):
    """Parse input text and return the output text."""
    lines = data.split("\n")
    if not lines:
        return ""

    n = int(lines[0].strip())
    if n == 0:
        return ""

    intervals = []
    for i in range(1, n + 1):
        a, b = map(int, lines[i].split())
        intervals.append((a, b))

    result = merge_intervals(intervals)
    return "\n".join(f"{a} {b}" for a, b in result)


def selftest():
    # Rule: merging overlapping intervals.
    assert merge_intervals([(1, 3), (2, 6)]) == [[1, 6]]

    # Rule: merging adjacent intervals (no integer between them).
    assert merge_intervals([(1, 2), (3, 4)]) == [[1, 4]]

    # Rule: non-adjacent intervals do not merge.
    assert merge_intervals([(1, 2), (4, 5)]) == [[1, 2], [4, 5]]

    # Rule: intervals contained within another merge away.
    assert merge_intervals([(1, 10), (2, 3)]) == [[1, 10]]

    # Rule: negative values supported.
    assert merge_intervals([(-5, -1), (-2, 0)]) == [[-5, 0]]

    # Rule: empty input yields empty output.
    assert merge_intervals([]) == []

    # Rule: output sorted by start.
    assert merge_intervals([(8, 10), (1, 3)]) == [[1, 3], [8, 10]]

    # Rule: n == 0 prints nothing.
    assert solve("0\n") == ""

    # Rule: full example 1.
    assert solve("3\n1 3\n2 6\n8 10\n") == "1 6\n8 10"

    # Rule: full example 2.
    assert solve("2\n1 2\n3 4\n") == "1 4"

    # Rule: single interval unchanged.
    assert solve("1\n5 9\n") == "5 9"


if __name__ == "__main__":
    data = sys.stdin.read()
    output = solve(data)
    if output:
        sys.stdout.write(output + "\n")
