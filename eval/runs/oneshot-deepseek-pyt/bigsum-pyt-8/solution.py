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


def parse_input(text):
    numbers = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        numbers.append(int(line))
    return numbers


def solve(text):
    numbers = parse_input(text)
    total, best = compute(numbers)
    return f"{total}\n{best}\n"


def selftest():
    # Example from the task
    assert solve("3\n-10\n4\n") == "-3\n3\n"

    # Empty input
    assert solve("") == "0\n0\n"
    assert solve("\n\n\n") == "0\n0\n"

    # Blank lines ignored
    assert solve("5\n\n-2\n\n") == "3\n5\n"

    # Maximum prefix sum never less than 0 (all negative)
    assert solve("-1\n-2\n-3\n") == "-6\n0\n"

    # Single positive
    assert solve("7\n") == "7\n7\n"

    # Single negative
    assert solve("-7\n") == "-7\n0\n"

    # Prefix max occurs before the end
    assert solve("10\n-100\n5\n") == "-85\n10\n"

    # Exact sum beyond 64 bits
    big = 10**18
    text = "\n".join([str(big)] * 100000)
    total, best = compute(parse_input(text))
    assert total == big * 100000
    assert best == big * 100000

    # Negative beyond 64 bits
    text = "\n".join([str(-big)] * 100000)
    total, best = compute(parse_input(text))
    assert total == -big * 100000
    assert best == 0

    # Mixed large values
    text = f"{big}\n{big}\n{-3*big}\n{big}\n"
    total, best = compute(parse_input(text))
    assert total == 0
    assert best == 2 * big

    # compute directly
    assert compute([]) == (0, 0)
    assert compute([1, -1, 1]) == (1, 1)
    assert compute([-5, 10, -20, 30]) == (15, 15)


if __name__ == "__main__":
    data = sys.stdin.read()
    sys.stdout.write(solve(data))
