import sys


def parse_ints(text):
    """Yield integers from lines of text, ignoring blank lines."""
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        yield int(line)


def compute(numbers):
    """Return (exact sum, maximum prefix sum including empty prefix)."""
    total = 0
    prefix = 0
    best = 0
    for x in numbers:
        total += x
        prefix += x
        if prefix > best:
            best = prefix
    return total, best


def solve(text):
    """Return the two output lines as a single string for given input text."""
    total, best = compute(parse_ints(text))
    return f"{total}\n{best}\n"


def selftest():
    # Rule: exact sum of all integers is printed.
    assert compute([3, -10, 4])[0] == -3
    # Rule: max prefix sum, empty prefix counts (never less than 0).
    assert compute([3, -10, 4])[1] == 3
    # Rule: empty input prints 0 and 0.
    assert compute([]) == (0, 0)
    assert solve("") == "0\n0\n"
    # Rule: blank lines are ignored.
    assert list(parse_ints("3\n\n  \n-10\n4\n")) == [3, -10, 4]
    assert solve("3\n\n-10\n\n4\n") == "-3\n3\n"
    # Edge: all negative -> max prefix is 0 (empty prefix).
    assert compute([-5, -2, -9]) == (-16, 0)
    # Edge: all positive -> max prefix is the total.
    assert compute([1, 2, 3]) == (6, 6)
    # Edge: empty prefix counted even when first value negative.
    assert compute([-1, 5]) == (4, 4)
    # Edge: max prefix can occur before the end.
    assert compute([10, -20, 5]) == (-5, 10)
    # Rule: exact sums can exceed 64 bits.
    big = 10 ** 18
    n = 100000
    assert compute([big] * n)[0] == big * n
    assert compute([big] * n)[1] == big * n
    # Edge: extreme allowed magnitude.
    assert compute([-(10 ** 18), 10 ** 18]) == (0, 0)
    # Edge: single zero.
    assert compute([0]) == (0, 0)
    # Edge: single positive.
    assert compute([7]) == (7, 7)
    # Edge: single negative.
    assert compute([-7]) == (-7, 0)
    # Rule: output has two lines.
    out = solve("5\n")
    assert out.count("\n") == 2 and out.endswith("\n")


def main():
    data = sys.stdin.read()
    sys.stdout.write(solve(data))


if __name__ == "__main__":
    main()
