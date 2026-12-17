import sys


def compute_sums(numbers):
    """Return (total_sum, maximum_prefix_sum) for the given sequence."""
    total = 0
    prefix = 0
    best = 0  # empty prefix counts, so never less than 0
    for x in numbers:
        total += x
        prefix += x
        if prefix > best:
            best = prefix
    return total, best


def parse_input(text):
    """Parse integers one per line, ignoring blank lines."""
    numbers = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        numbers.append(int(line))
    return numbers


def main():
    text = sys.stdin.read()
    numbers = parse_input(text)
    total, best = compute_sums(numbers)
    sys.stdout.write(f"{total}\n{best}\n")


def selftest():
    # Example from the task
    assert compute_sums([3, -10, 4]) == (-3, 3)

    # Empty input -> 0, 0
    assert compute_sums([]) == (0, 0)

    # All negative -> max prefix is empty prefix = 0
    assert compute_sums([-1, -2, -3]) == (-6, 0)

    # All positive
    assert compute_sums([1, 2, 3]) == (6, 6)

    # Prefix max in the middle: prefixes 5, -5, 15, 14
    assert compute_sums([5, -10, 20, -1]) == (14, 15)

    # Prefix max attained before a drop
    assert compute_sums([10, -1, -1, -1]) == (7, 10)

    # Single zero
    assert compute_sums([0]) == (0, 0)

    # Single negative
    assert compute_sums([-5]) == (-5, 0)

    # Large values exceeding 64-bit range
    big = 10**18
    total, best = compute_sums([big, big, big])
    assert total == 3 * big
    assert best == 3 * big

    # Large negative values
    total, best = compute_sums([-big, -big])
    assert total == -2 * big
    assert best == 0

    # Mixed large values
    total, best = compute_sums([big, -big, big])
    assert total == big
    assert best == big

    # Blank lines ignored by parser
    assert parse_input("3\n\n-10\n   \n4\n") == [3, -10, 4]

    # Parser with leading/trailing whitespace
    assert parse_input("  7  \n\t-2\t\n") == [7, -2]

    # Parser on empty text
    assert parse_input("") == []
    assert parse_input("\n\n  \n") == []

    # Prefix max where best occurs at the very end
    assert compute_sums([-5, 10, 10]) == (15, 15)

    # Best is zero when total is negative but prefixes never positive
    assert compute_sums([-1, 0]) == (-1, 0)

    # Ensure empty-prefix rule: first element negative, later positive
    assert compute_sums([-100, 50]) == (-50, 0)

    # Ensure we do not reset incorrectly: prefix sums 2, 1, 3, -2, 1
    assert compute_sums([2, -1, 2, -5, 3]) == (1, 3)

    # Maximum prefix over k>=0 with at least one positive prefix
    # prefixes: -2, 1, -3, 2
    assert compute_sums([-2, 3, -4, 5]) == (2, 2)


if __name__ == "__main__":
    selftest()
    main()
