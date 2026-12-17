import sys


def parse_ints(text):
    """Parse integers, one per line, ignoring blank lines."""
    result = []
    for line in text.splitlines():
        line = line.strip()
        if line:
            result.append(int(line))
    return result


def compute(values):
    """Return (total_sum, max_prefix_sum) where empty prefix counts (>= 0)."""
    total = 0
    running = 0
    best = 0
    for x in values:
        total += x
        running += x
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
    assert solve("\n\n  \n") == "0\n0\n"

    # Rule: ignore blank lines.
    assert parse_ints("3\n\n-10\n  \n4\n") == [3, -10, 4]

    # Example from task.
    assert compute([3, -10, 4]) == (-3, 3)
    assert solve("3\n-10\n4\n") == "-3\n3\n"

    # Rule: empty prefix counts, so max prefix >= 0.
    assert compute([-5, -6]) == (-11, 0)
    assert compute([-1]) == (-1, 0)

    # Rule: prefix sums.
    assert compute([1, 2, 3]) == (6, 6)
    assert compute([5, -10, 20]) == (15, 20)
    # prefix sums: 5, -5, 15 -> max 15
    assert compute([5, -10, 20])[1] == 15
    # prefix sums: 10, 5, 15, 0 -> max 15
    assert compute([10, -5, 10, -15])[1] == 15

    # Rule: exact sums beyond 64 bits.
    big = 10**18
    vals = [big] * 100000
    total, best = compute(vals)
    assert total == 10**18 * 100000
    assert best == total
    assert total > 2**63 - 1

    # Rule: negative large values.
    vals = [-big] * 100000
    total, best = compute(vals)
    assert total == -(10**18 * 100000)
    assert best == 0
    assert total < -(2**63)

    # Single value.
    assert compute([7]) == (7, 7)
    assert compute([-7]) == (-7, 0)

    # Whitespace-only lines ignored, negative numbers parsed.
    assert parse_ints("  -42  \n\n+17\n") == [-42, 17]


def main():
    data = sys.stdin.read()
    sys.stdout.write(solve(data))


if __name__ == "__main__":
    main()
