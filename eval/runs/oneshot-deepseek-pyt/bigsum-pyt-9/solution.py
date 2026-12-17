import sys


def parse_integers(lines):
    """Parse integers from lines, ignoring blank lines (whitespace-only lines)."""
    result = []
    for line in lines:
        s = line.strip()
        if s == "":
            continue
        result.append(int(s))
    return result


def compute(numbers):
    """Return (exact_sum, maximum prefix sum with empty prefix allowed)."""
    total = 0
    best = 0
    running = 0
    for x in numbers:
        total += x
        running += x
        if running > best:
            best = running
    return total, best


def format_output(numbers):
    total, best = compute(numbers)
    return f"{total}\n{best}\n"


def selftest():
    # Rule: empty input prints 0 and 0.
    assert compute([]) == (0, 0)
    assert format_output([]) == "0\n0\n"

    # Rule: exact sum (can exceed 64 bits).
    big = 10**18
    assert compute([big, big, big]) == (3 * big, 3 * big)
    assert compute([-big, -big, -big]) == (-3 * big, 0)

    # Rule: maximum prefix sum, empty prefix counts (never less than 0).
    assert compute([-5, -3, -1]) == (-9, 0)
    assert compute([3, -10, 4]) == (-3, 3)

    # Example from the task.
    assert format_output([3, -10, 4]) == "-3\n3\n"

    # Rule: blank lines are ignored.
    assert parse_integers(["3\n", "\n", "   \n", "-10\n", "4\n"]) == [3, -10, 4]
    assert parse_integers([]) == []
    assert parse_integers(["\n", "  \n", "\t\n"]) == []

    # Single element cases.
    assert compute([7]) == (7, 7)
    assert compute([-7]) == (-7, 0)
    assert compute([0]) == (0, 0)

    # Prefix max occurs in the middle / at the end.
    assert compute([1, 2, 3, -10]) == (-4, 6)
    assert compute([-1, 5, -2, 3]) == (5, 5)
    assert compute([-1, 5, -2, 3, 10]) == (15, 15)

    # Mixed with zeros: prefixes 0,-1,-1,1,1 => max 1.
    assert compute([0, -1, 0, 2, 0]) == (1, 1)

    # Large magnitude with cancellation.
    assert compute([10**18, -(10**18), 10**18]) == (10**18, 10**18)

    # Parsing with leading/trailing whitespace.
    assert parse_integers(["  42  \n", "\n", "\t-17\t\n"]) == [42, -17]

    # Output format ends with newline and has exactly two lines.
    out = format_output([1, 2, 3])
    assert out == "6\n6\n"
    assert out.count("\n") == 2


def main():
    data = sys.stdin.read().splitlines()
    numbers = parse_integers(data)
    sys.stdout.write(format_output(numbers))


if __name__ == "__main__":
    main()
