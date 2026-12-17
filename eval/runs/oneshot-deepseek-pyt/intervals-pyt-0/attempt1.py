import sys


def merge_intervals(intervals):
    """
    Merge closed integer intervals that overlap or are adjacent.
    Adjacent means: next.start <= current.end + 1.
    Returns list of merged [a, b] sorted by start.
    """
    if not intervals:
        return []
    intervals = sorted(intervals, key=lambda x: (x[0], x[1]))
    merged = []
    cur_a, cur_b = intervals[0]
    for a, b in intervals[1:]:
        if a <= cur_b + 1:
            if b > cur_b:
                cur_b = b
        else:
            merged.append([cur_a, cur_b])
            cur_a, cur_b = a, b
    merged.append([cur_a, cur_b])
    return merged


def selftest():
    # Empty input
    assert merge_intervals([]) == []

    # Single interval
    assert merge_intervals([[5, 5]]) == [[5, 5]]

    # Overlapping intervals
    assert merge_intervals([[1, 3], [2, 6]]) == [[1, 6]]

    # Adjacent intervals merge ([1,2] and [3,4] -> [1,4])
    assert merge_intervals([[1, 2], [3, 4]]) == [[1, 4]]

    # Non-adjacent intervals do not merge ([1,2] and [4,5])
    assert merge_intervals([[1, 2], [4, 5]]) == [[1, 2], [4, 5]]

    # Example from task
    assert merge_intervals([[1, 3], [2, 6], [8, 10]]) == [[1, 6], [8, 10]]

    # Nested intervals
    assert merge_intervals([[1, 10], [2, 3], [4, 5]]) == [[1, 10]]

    # Intervals given out of order
    assert merge_intervals([[8, 10], [1, 3], [2, 6]]) == [[1, 6], [8, 10]]

    # Negative values
    assert merge_intervals([[-5, -3], [-2, 0]]) == [[-5, 0]]
    assert merge_intervals([[-5, -3], [-1, 0]]) == [[-5, -3], [-1, 0]]

    # Touching at a single point (overlap)
    assert merge_intervals([[1, 5], [5, 8]]) == [[1, 8]]

    # Duplicate intervals
    assert merge_intervals([[1, 2], [1, 2]]) == [[1, 2]]

    # Chain merging where one interval bridges two others
    assert merge_intervals([[1, 2], [5, 6], [3, 4]]) == [[1, 6]]

    # Large gap between intervals
    assert merge_intervals([[0, 0], [100, 200], [201, 300]]) == [[0, 0], [100, 300]]

    # 32-bit boundary values
    assert merge_intervals([[-2147483648, -2147483647],
                            [-2147483646, 2147483647]]) == [[-2147483648, 2147483647]]


def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    n = int(data[0])
    if n == 0:
        return
    intervals = []
    idx = 1
    for _ in range(n):
        a = int(data[idx]); b = int(data[idx + 1])
        idx += 2
        intervals.append([a, b])
    merged = merge_intervals(intervals)
    out = "\n".join(f"{a} {b}" for a, b in merged)
    sys.stdout.write(out + ("\n" if out else ""))


if __name__ == "__main__":
    selftest()
    main()
