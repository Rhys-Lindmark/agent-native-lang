import sys


def parse_ints(text):
    """Parse integers from lines, ignoring blank lines."""
    result = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        result.append(int(line))
    return result


def compute(numbers):
    """Return (total sum, maximum prefix sum including empty prefix)."""
    total = 0
    best = 0
    running = 0
    for x in numbers:
        total += x
        running += x
        if running > best:
            best = running
    return total, best


def selftest():
    # Empty input -> (0, 0)
    assert compute([]) == (0, 0)

    # Single positive
    assert compute([5]) == (5, 5)

    # Single negative: max prefix includes empty prefix -> 0
    assert compute([-5]) == (-5, 0)

    # Example from task
    assert compute([3, -10, 4]) == (-3, 3)

    # All negative -> best is 0
    assert compute([-1, -2, -3]) == (-6, 0)

    # All positive -> best is total
    assert compute([1, 2, 3]) == (6, 6)

    # Prefix peak in the middle
    assert compute([1, 2, -10, 5]) == (-2, 3)

    # Prefix peak at the end
    assert compute([-1, -1, 10]) == (8, 10)

    # Exactness beyond 64 bits
    big = 10**18
    nums = [big] * 100000
    total, best = compute(nums)
    assert total == big * 100000
    assert best == big * 100000
    assert total > 2**63 - 1

    # Negative large sum
    nums = [-big] * 100000
    total, best = compute(nums)
    assert total == -big * 100000
    assert best == 0
    assert total < -(2**63)

    # Blank lines ignored by parser
    assert parse_ints("3\n\n-10\n   \n4\n") == [3, -10, 4]
    assert parse_ints("") == []
    assert parse_ints("\n\n  \n") == []

    # Parser handles whitespace around numbers
    assert parse_ints("  7  \n -8 \n") == [7, -8]
    assert compute(parse_ints("  7  \n -8 \n")) == (-1, 7)


def main():
    data = sys.stdin.read()
    numbers = parse_ints(data)
    total, best = compute(numbers)
    sys.stdout.write(f"{total}\n{best}\n")


if __name__ == "__main__":
    main()
