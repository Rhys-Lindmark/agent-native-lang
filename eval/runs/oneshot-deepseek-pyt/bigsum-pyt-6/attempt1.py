import sys


def compute(numbers):
    total = 0
    max_prefix = 0
    current = 0
    for x in numbers:
        total += x
        current += x
        if current > max_prefix:
            max_prefix = current
    return total, max_prefix


def parse_input(text):
    numbers = []
    for line in text.splitlines():
        line = line.strip()
        if line == "":
            continue
        numbers.append(int(line))
    return numbers


def solve(text):
    numbers = parse_input(text)
    total, max_prefix = compute(numbers)
    return f"{total}\n{max_prefix}\n"


def selftest():
    # Rule: exact sum of all integers
    assert compute([3, -10, 4]) == (-3, 3)
    # Rule: maximum prefix sum, empty prefix counts (never less than 0)
    assert compute([-1, -2, -3]) == (-6, 0)
    assert compute([]) == (0, 0)
    # Rule: empty input prints 0 and 0
    assert solve("") == "0\n0\n"
    assert solve("\n\n") == "0\n0\n"
    # Rule: ignore blank lines
    assert parse_input("3\n\n-10\n\n4\n") == [3, -10, 4]
    assert parse_input("5\n\n\n") == [5]
    # Rule: single integer
    assert compute([7]) == (7, 7)
    assert compute([-7]) == (-7, 0)
    # Rule: exact sums can exceed 64 bits
    big = 10**18
    assert compute([big, big, big]) == (3 * big, 3 * big)
    assert compute([big, -big, big]) == (big, big)
    # Rule: max prefix can occur in middle
    assert compute([5, -10, 20, -1]) == (14, 20)
    # Rule: example from statement
    assert solve("3\n-10\n4\n") == "-3\n3\n"
    # Rule: whitespace-padded lines
    assert parse_input("  3  \n -10 \n 4\n") == [3, -10, 4]
    # Rule: leading zeros / plus sign parse fine
    assert parse_input("+0007\n-0003\n") == [7, -3]
    # Rule: max prefix with all positive
    assert compute([1, 2, 3, 4]) == (10, 10)
    # Rule: max prefix equals total when all nonnegative
    assert compute([0, 0, 5, 0]) == (5, 5)
    # Rule: zero-only input
    assert compute([0, 0, 0]) == (0, 0)
    # Rule: alternating values
    assert compute([10, -5, 10, -20, 5]) == (0, 15)


def main():
    data = sys.stdin.read()
    sys.stdout.write(solve(data))


if __name__ == "__main__":
    main()
