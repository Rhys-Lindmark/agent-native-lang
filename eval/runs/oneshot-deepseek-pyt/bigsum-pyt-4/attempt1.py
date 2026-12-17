import sys


def parse_ints(text: str) -> list[int]:
    """Parse integers from text, one per line, ignoring blank lines."""
    result = []
    for line in text.splitlines():
        line = line.strip()
        if line == "":
            continue
        result.append(int(line))
    return result


def compute(nums: list[int]) -> tuple[int, int]:
    """Return (total_sum, max_prefix_sum) with empty prefix allowed."""
    total = 0
    prefix = 0
    best = 0
    for x in nums:
        total += x
        prefix += x
        if prefix > best:
            best = prefix
    return total, best


def format_output(nums: list[int]) -> str:
    total, best = compute(nums)
    return f"{total}\n{best}\n"


def selftest() -> None:
    # Rule: empty input prints 0 and 0.
    assert compute([]) == (0, 0)
    assert format_output([]) == "0\n0\n"

    # Rule: exact sum of all integers.
    assert compute([3, -10, 4]) == (-3, 3)

    # Rule: maximum prefix sum, empty prefix counts (never less than 0).
    assert compute([-5, -2, -3]) == (-10, 0)
    assert compute([1, 2, 3]) == (6, 6)
    assert compute([-1, 5, -2, 3]) == (5, 6)
    assert compute([0]) == (0, 0)

    # Rule: ignore blank lines.
    assert parse_ints("3\n\n-10\n\n\n4\n") == [3, -10, 4]
    assert parse_ints("") == []
    assert parse_ints("\n\n\n") == []
    assert parse_ints("   \n 7 \n") == [7]

    # Rule: exact sums can exceed 64 bits.
    big = 10**18
    nums = [big] * 100000
    total, best = compute(nums)
    assert total == 10**23
    assert best == 10**23
    assert total > 2**63 - 1

    # Negative large values.
    assert compute([-big, -big, 5]) == (-2 * big + 5, 0)

    # Example end-to-end via parse + format.
    assert format_output(parse_ints("3\n-10\n4\n")) == "-3\n3\n"

    # Single integer cases.
    assert compute([7]) == (7, 7)
    assert compute([-7]) == (-7, 0)
    assert compute([0]) == (0, 0)


def main() -> None:
    data = sys.stdin.read()
    nums = parse_ints(data)
    sys.stdout.write(format_output(nums))


if __name__ == "__main__":
    main()
