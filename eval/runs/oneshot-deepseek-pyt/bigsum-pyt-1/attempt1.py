import sys


def parse_ints(text):
    """Yield integers from text, one per non-blank line."""
    for line in text.splitlines():
        s = line.strip()
        if s:
            yield int(s)


def compute(nums):
    """Return (total_sum, max_prefix_sum_including_empty)."""
    total = 0
    prefix = 0
    best = 0  # empty prefix
    for x in nums:
        total += x
        prefix += x
        if prefix > best:
            best = prefix
    return total, best


def solve(text):
    """Return the two output lines as a string."""
    total, best = compute(parse_ints(text))
    return f"{total}\n{best}"


def selftest():
    # Rule: exact sum of all integers.
    assert compute([3, -10, 4])[0] == -3
    # Rule: max prefix sum includes empty prefix (never less than 0).
    assert compute([3, -10, 4])[1] == 3
    assert compute([-1, -2, -3])[1] == 0
    # Rule: empty input prints 0 and 0.
    assert solve("") == "0\n0"
    assert solve("\n\n  \n") == "0\n0"
    # Rule: blank lines are ignored.
    assert solve("5\n\n-2\n   \n7\n") == "10\n10"
    # Rule: single positive / negative.
    assert compute([42]) == (42, 42)
    assert compute([-42]) == (-42, 0)
    # Rule: max prefix can occur before the end.
    assert compute([10, -5, -5, 1]) == (1, 10)
    # Rule: exactness beyond 64 bits.
    big = 10**18
    assert compute([big, big, big]) == (3 * big, 3 * big)
    assert compute([big, -big, big]) == (big, big)
    # Rule: large negative accumulation.
    assert compute([-big, -big]) == (-2 * big, 0)
    # Rule: whitespace around numbers tolerated.
    assert solve("  1  \n\t2\t\n") == "3\n3"


def main():
    data = sys.stdin.read()
    sys.stdout.write(solve(data))


if __name__ == "__main__":
    selftest()
    main()
