import sys


def parse_ints(text):
    """Parse integers from lines of text, ignoring blank lines."""
    result = []
    for line in text.splitlines():
        line = line.strip()
        if line == "":
            continue
        result.append(int(line))
    return result


def compute(nums):
    """Return (exact_sum, max_prefix_sum) where empty prefix counts as 0."""
    total = 0
    prefix = 0
    best = 0
    for x in nums:
        total += x
        prefix += x
        if prefix > best:
            best = prefix
    return total, best


def solve(text):
    nums = parse_ints(text)
    total, best = compute(nums)
    return f"{total}\n{best}\n"


def selftest():
    # Rule: exact sum of all integers.
    assert compute([3, -10, 4])[0] == -3
    # Rule: max prefix sum, empty prefix counts (never less than 0).
    assert compute([3, -10, 4])[1] == 3
    assert compute([-5, -1])[1] == 0
    assert compute([])[1] == 0
    # Empty input prints 0 and 0.
    assert compute([]) == (0, 0)
    assert solve("") == "0\n0\n"
    # Blank lines are ignored.
    assert parse_ints("3\n\n-10\n\n4\n") == [3, -10, 4]
    assert solve("3\n\n-10\n\n4\n") == "-3\n3\n"
    # Exact sums can exceed 64 bits.
    big = 10 ** 18
    total, best = compute([big, big, big, big, big, big, big, big, big, big])
    assert total == 10 * big
    assert best == 10 * big
    assert total > 2 ** 63 - 1
    # Negative values, max prefix earlier than end.
    assert compute([5, -1, -1, -1]) == (2, 5)
    # Single positive and single negative.
    assert compute([7]) == (7, 7)
    assert compute([-7]) == (-7, 0)
    # Prefix sum can be zero.
    assert compute([1, -1]) == (0, 1)
    # Large count works (100000 entries).
    many = [1] * 100000
    assert compute(many) == (100000, 100000)
    # Whitespace around integers is handled.
    assert parse_ints("  3  \n -10 \n\t4\t\n") == [3, -10, 4]


def main():
    data = sys.stdin.read()
    sys.stdout.write(solve(data))


if __name__ == "__main__":
    main()
