import sys

def compute_sums(numbers):
    """
    Given a list of integers, return (total_sum, max_prefix_sum).
    The empty prefix counts, so max_prefix_sum >= 0.
    """
    total = 0
    prefix = 0
    max_prefix = 0  # empty prefix
    for x in numbers:
        total += x
        prefix += x
        if prefix > max_prefix:
            max_prefix = prefix
    return total, max_prefix


def parse_input(text):
    """
    Parse integers, one per line, ignoring blank lines.
    """
    numbers = []
    for line in text.splitlines():
        line = line.strip()
        if line == "":
            continue
        numbers.append(int(line))
    return numbers


def selftest():
    # Rule: empty input prints 0 and 0
    assert compute_sums([]) == (0, 0)

    # Rule: exact sum and max prefix sum (example from task)
    assert compute_sums([3, -10, 4]) == (-3, 3)

    # Rule: max prefix sum never less than 0 (all negatives)
    assert compute_sums([-5, -3, -1]) == (-9, 0)

    # Rule: single positive
    assert compute_sums([7]) == (7, 7)

    # Rule: single negative
    assert compute_sums([-7]) == (-7, 0)

    # Rule: single zero
    assert compute_sums([0]) == (0, 0)

    # Rule: prefix maximum occurs in the middle
    assert compute_sums([1, 2, 3, -100, 5]) == (-89, 6)

    # Rule: exact sums can exceed 64 bits
    big = 10**18
    n = 100000
    nums = [big] * n
    total, mp = compute_sums(nums)
    assert total == big * n
    assert mp == big * n
    # This exceeds 2**63 - 1
    assert total > 2**63 - 1

    # Rule: blank lines ignored in parsing
    assert parse_input("3\n\n-10\n\n4\n") == [3, -10, 4]

    # Rule: parse_input handles empty string
    assert parse_input("") == []

    # Rule: parse_input handles only blank lines
    assert parse_input("\n\n\n") == []

    # Rule: whitespace-only lines are blank
    assert parse_input("   \n\t\n5\n") == [5]

    # Rule: negative numbers parse correctly
    assert parse_input("-1000000000000000000\n") == [-10**18]

    # Rule: max prefix with zero values
    assert compute_sums([0, 0, 0]) == (0, 0)

    # Rule: max prefix resets after deep negative
    assert compute_sums([10, -20, 5, 5, 5]) == (5, 10)

    # Rule: large negative then large positive
    assert compute_sums([-(10**18), 10**18]) == (0, 0)

    # Rule: all zeros large count
    assert compute_sums([0] * 100000) == (0, 0)


def main():
    data = sys.stdin.read()
    numbers = parse_input(data)
    total, max_prefix = compute_sums(numbers)
    sys.stdout.write(f"{total}\n{max_prefix}\n")


if __name__ == "__main__":
    selftest()
    main()
