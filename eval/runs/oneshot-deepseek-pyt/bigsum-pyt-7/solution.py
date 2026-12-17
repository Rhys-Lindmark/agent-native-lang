import sys


def parse_integers(lines):
    """Yield integers from lines, ignoring blank (whitespace-only) lines."""
    for line in lines:
        s = line.strip()
        if s == "":
            continue
        yield int(s)


def compute(nums):
    """Return (total_sum, max_prefix_sum) where empty prefix counts as 0."""
    total = 0
    prefix = 0
    best = 0
    for x in nums:
        total += x
        prefix += x
        if prefix > best:
            best = prefix
    return total, best


def selftest():
    # Rule: exact sum of all integers
    assert compute([3, -10, 4]) == (-3, 3)
    # Rule: max prefix sum, empty prefix counts (never less than 0)
    assert compute([]) == (0, 0)
    assert compute([-5, -1]) == (-6, 0)
    assert compute([1, 2, 3]) == (6, 6)
    assert compute([-2, 5, -10, 4]) == (-3, 3)
    # Rule: blank lines ignored
    assert list(parse_integers(["3\n", "\n", "  \n", "-10\n", "4\n"])) == [3, -10, 4]
    # Edge: values up to 1e18, sums can exceed 64 bits
    big = 10**18
    assert compute([big, big, big]) == (3 * big, 3 * big)
    assert compute([-big, -big]) == (-2 * big, 0)
    # Edge: single element
    assert compute([7]) == (7, 7)
    assert compute([-7]) == (-7, 0)
    # Edge: max prefix occurs before the end
    assert compute([10, -100, 50]) == (-40, 10)


def main():
    nums = list(parse_integers(sys.stdin))
    total, best = compute(nums)
    sys.stdout.write(f"{total}\n{best}\n")


if __name__ == "__main__":
    main()
