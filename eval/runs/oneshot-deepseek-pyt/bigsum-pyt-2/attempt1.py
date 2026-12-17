import sys


def compute(numbers):
    total = 0
    best = 0
    running = 0
    for x in numbers:
        total += x
        running += x
        if running > best:
            best = running
    return total, best


def parse_input(stream):
    numbers = []
    for line in stream:
        line = line.strip()
        if not line:
            continue
        numbers.append(int(line))
    return numbers


def selftest():
    # Rule: exact sum of all integers.
    assert compute([3, -10, 4]) == (-3, 3)
    # Rule: maximum prefix sum with empty prefix counted (never less than 0).
    assert compute([-1, -2, -3]) == (-6, 0)
    # Rule: empty input prints 0 and 0.
    assert compute([]) == (0, 0)
    # Rule: blank lines are ignored.
    assert parse_input(["3\n", "\n", "  \n", "-10\n", "4\n"]) == [3, -10, 4]
    # Rule: sums can exceed 64 bits (exact).
    big = 10**18
    total, best = compute([big, big, big])
    assert total == 3 * big
    assert best == 3 * big
    # Rule: negative large values handled exactly.
    total, best = compute([-big, -big])
    assert total == -2 * big
    assert best == 0
    # Rule: max prefix sum tracks running max correctly.
    assert compute([5, -10, 20, -3]) == (12, 20)
    # Rule: single positive.
    assert compute([7]) == (7, 7)
    # Rule: single negative.
    assert compute([-7]) == (-7, 0)


def main():
    numbers = parse_input(sys.stdin)
    total, best = compute(numbers)
    sys.stdout.write(f"{total}\n{best}\n")


if __name__ == "__main__":
    selftest()
    main()
