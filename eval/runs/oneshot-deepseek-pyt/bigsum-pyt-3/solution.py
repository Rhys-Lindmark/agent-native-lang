import sys


def parse_ints(text):
    """Parse integers from text, one per line, ignoring blank lines."""
    result = []
    for line in text.splitlines():
        line = line.strip()
        if line == "":
            continue
        result.append(int(line))
    return result


def compute(values):
    """Return (total_sum, max_prefix_sum) with empty prefix counting."""
    total = 0
    running = 0
    best = 0  # empty prefix
    for v in values:
        total += v
        running += v
        if running > best:
            best = running
    return total, best


def solve(text):
    values = parse_ints(text)
    total, best = compute(values)
    return f"{total}\n{best}\n"


def selftest():
    # Rule: empty input prints 0 and 0.
    assert compute([]) == (0, 0)
    assert solve("") == "0\n0\n"

    # Rule: blank lines are ignored.
    assert parse_ints("3\n\n-10\n\n4\n") == [3, -10, 4]
    assert parse_ints("\n\n\n") == []

    # Example from task.
    assert solve("3\n-10\n4\n") == "-3\n3\n"

    # Rule: empty prefix counts, so max prefix sum is never negative.
    assert compute([-5, -2, -3]) == (-10, 0)
    assert compute([-1]) == (-1, 0)

    # Rule: maximum prefix sum over all prefixes.
    assert compute([1, 2, 3]) == (6, 6)
    assert compute([1, -2, 3, -1, 4]) == (5, 5)
    assert compute([2, -1, 2]) == (3, 3)
    assert compute([10, -100, 50]) == (-40, 10)

    # Rule: exact sums, can exceed 64 bits.
    big = 10**18
    vals = [big] * 100000
    total, best = compute(vals)
    assert total == 10**23
    assert best == 10**23

    # Rule: negative big values.
    assert compute([-big, -big]) == (-2 * 10**18, 0)

    # Rule: single element handling.
    assert compute([7]) == (7, 7)
    assert compute([-7]) == (-7, 0)

    # Rule: prefix can recover after deep negative dip.
    assert compute([-10, 20, -5, 30]) == (35, 35)

    # Rule: total sum can be negative while max prefix is positive.
    total, best = compute([100, -200])
    assert total == -100
    assert best == 100

    # Rule: whitespace around numbers is tolerated.
    assert parse_ints("  3  \n -10 \n") == [3, -10]


def main():
    data = sys.stdin.read()
    sys.stdout.write(solve(data))


if __name__ == "__main__":
    selftest()
    main()
