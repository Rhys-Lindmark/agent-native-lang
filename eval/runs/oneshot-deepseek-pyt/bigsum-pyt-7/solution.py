import sys


def parse_integers(lines):
    """Parse integers from lines, ignoring blank lines."""
    result = []
    for line in lines:
        s = line.strip()
        if s == "":
            continue
        result.append(int(s))
    return result


def compute(numbers):
    """Return (exact_sum, max_prefix_sum) where empty prefix counts."""
    total = 0
    prefix = 0
    best = 0
    for x in numbers:
        total += x
        prefix += x
        if prefix > best:
            best = prefix
    return total, best


def format_output(numbers):
    total, best = compute(numbers)
    return f"{total}\n{best}\n"


def selftest():
    # Rule: empty input prints 0 and 0
    assert compute([]) == (0, 0), "empty input"
    assert format_output([]) == "0\n0\n", "empty input format"

    # Rule: example case
    assert compute([3, -10, 4]) == (-3, 3), "example values"
    assert format_output([3, -10, 4]) == "-3\n3\n", "example format"

    # Rule: max prefix sum is never less than 0 (empty prefix counts)
    assert compute([-1, -2, -3]) == (-6, 0), "all negative -> best is 0"
    assert compute([-5]) == (-5, 0), "single negative"
    assert compute([0]) == (0, 0), "single zero"

    # Rule: exact sum can exceed 64 bits
    big = 10**18
    nums = [big, big, big, big, big, big, big, big, big, big]  # 10 * 10^18
    total, best = compute(nums)
    assert total == 10 * big, "sum exceeds 64-bit"
    assert total > 2**63, "sum indeed exceeds signed 64-bit range"
    assert best == total, "all positive prefix max equals total"

    # Rule: prefix sums tracked correctly (max might occur before the end)
    # prefixes: 5, -5, 15, 12 -> max 15, total 12
    assert compute([5, -10, 20, -3]) == (12, 15), "max prefix in middle"
    # prefixes: -2, 3, -7, 93, 92 -> max 93, total 92
    assert compute([-2, 5, -10, 100, -1]) == (92, 93), "max prefix before end"

    # Rule: blank lines ignored
    lines = ["3\n", "\n", "   \n", "-10\n", "\n", "4\n", "  \n"]
    parsed = parse_integers(lines)
    assert parsed == [3, -10, 4], "blank lines ignored"
    assert compute(parsed) == (-3, 3), "parsed matches example"

    # Rule: whitespace around integers handled
    assert parse_integers(["  42  \n", "\t-7\t\n"]) == [42, -7], "strip whitespace"

    # Rule: single positive integer
    assert compute([7]) == (7, 7), "single positive"

    # Rule: large negative values
    assert compute([-(10**18), -(10**18)]) == (-(2 * 10**18), 0), "large negatives"

    # Rule: mixed large values exact
    assert compute([10**18, -(10**18), 10**18]) == (10**18, 10**18), "mixed large"

    # Rule: zeros don't change best
    assert compute([0, 0, 0]) == (0, 0), "zeros"
    assert compute([-1, 0, 0]) == (-1, 0), "zeros after negative"
    assert compute([1, 0, 0]) == (1, 1), "zeros after positive"


def main():
    data = sys.stdin.read().splitlines()
    numbers = parse_integers(data)
    total, best = compute(numbers)
    sys.stdout.write(f"{total}\n{best}\n")


if __name__ == "__main__":
    main()
