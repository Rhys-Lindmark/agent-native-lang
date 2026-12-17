import sys


def parse_integers(text):
    """Parse integers, one per line, ignoring blank lines."""
    nums = []
    for line in text.splitlines():
        line = line.strip()
        if line == "":
            continue
        nums.append(int(line))
    return nums


def compute(nums):
    """Return (sum, max_prefix_sum) with max over k >= 0 (empty prefix = 0)."""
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
    nums = parse_integers(text)
    total, best = compute(nums)
    return f"{total}\n{best}\n"


def selftest():
    # Rule: empty input prints 0 and 0
    assert solve("") == "0\n0\n"
    assert solve("\n\n\n") == "0\n0\n"

    # Example from task
    assert solve("3\n-10\n4\n") == "-3\n3\n"

    # Blank lines are ignored
    assert solve("\n3\n\n-10\n\n4\n\n") == "-3\n3\n"

    # Single positive number
    assert solve("5\n") == "5\n5\n"

    # Single negative number: max prefix is empty (0)
    assert solve("-7\n") == "-7\n0\n"

    # All negatives, max prefix stays 0
    assert solve("-1\n-2\n-3\n") == "-6\n0\n"

    # Max prefix in the middle
    assert solve("1\n2\n-5\n3\n") == "1\n3\n"

    # Max prefix at the end
    assert solve("-1\n2\n3\n") == "4\n4\n"

    # Exceeding 64-bit range
    big = 10**18
    n = 100000
    text = ("\n".join([str(big)] * n)) + "\n"
    total, best = compute([big] * n)
    assert total == big * n
    assert best == big * n
    assert solve(text) == f"{big * n}\n{big * n}\n"

    # Large negative accumulation
    text2 = ("\n".join([str(-big)] * n)) + "\n"
    assert solve(text2) == f"{-big * n}\n0\n"

    # Mixed large values
    vals = [10**18, -(10**18), 10**18]
    t, b = compute(vals)
    assert t == 10**18
    assert b == 10**18

    # Prefix exactly zero
    assert solve("5\n-5\n") == "0\n5\n"

    # Direct function checks
    assert compute([]) == (0, 0)
    assert compute([1, -2, 3]) == (2, 2)

    # parse ignores whitespace-only lines
    assert parse_integers("  \n1\n\t\n2\n") == [1, 2]


if __name__ == "__main__":
    data = sys.stdin.read()
    sys.stdout.write(solve(data))
