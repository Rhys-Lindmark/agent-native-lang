import sys


def parse_integers(data: str) -> list[int]:
    """Parse integers from text, one per line, ignoring blank lines."""
    result = []
    for line in data.splitlines():
        line = line.strip()
        if line:
            result.append(int(line))
    return result


def compute_sums(nums: list[int]) -> tuple[int, int]:
    """Return (total_sum, maximum_prefix_sum_including_empty_prefix)."""
    total = 0
    prefix = 0
    max_prefix = 0  # empty prefix counts
    for x in nums:
        total += x
        prefix += x
        if prefix > max_prefix:
            max_prefix = prefix
    return total, max_prefix


def selftest() -> None:
    # Rule: ignore blank lines
    assert parse_integers("3\n\n-10\n\n4\n") == [3, -10, 4]
    assert parse_integers("") == []
    assert parse_integers("\n\n\n") == []

    # Rule: example behavior
    assert compute_sums([3, -10, 4]) == (-3, 3)

    # Rule: empty input prints 0 and 0
    assert compute_sums([]) == (0, 0)

    # Rule: empty prefix counts, so max prefix is never less than 0
    assert compute_sums([-5, -1, -2]) == (-8, 0)
    assert compute_sums([-1]) == (-1, 0)

    # Rule: maximum prefix sum, not maximum subarray sum
    assert compute_sums([-2, 5, -10, 3]) == (-4, 3)
    assert compute_sums([1, -2, 3, -1]) == (1, 3)

    # Rule: exact sums can exceed 64 bits
    big = 10**18
    nums = [big] * 100000
    total, max_prefix = compute_sums(nums)
    assert total == big * 100000
    assert max_prefix == big * 100000

    # Negative large values
    nums = [-big] * 100000
    total, max_prefix = compute_sums(nums)
    assert total == -big * 100000
    assert max_prefix == 0

    # Mixed large values
    nums = [big, -big, big, -big]
    assert compute_sums(nums) == (0, big)

    # Single positive
    assert compute_sums([7]) == (7, 7)

    # Prefix maximum occurs before the end
    assert compute_sums([10, -1, -100]) == (-91, 10)


def main() -> None:
    data = sys.stdin.read()
    nums = parse_integers(data)
    total, max_prefix = compute_sums(nums)
    sys.stdout.write(f"{total}\n{max_prefix}\n")


if __name__ == "__main__":
    selftest()
    main()
