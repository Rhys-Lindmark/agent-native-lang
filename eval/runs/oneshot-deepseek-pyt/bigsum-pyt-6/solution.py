import sys


def solve(lines):
    total = 0
    prefix = 0
    best = 0
    for line in lines:
        s = line.strip()
        if not s:
            continue
        x = int(s)
        total += x
        prefix += x
        if prefix > best:
            best = prefix
    return total, best


def selftest():
    # Rule: empty input prints 0 and 0.
    assert solve([]) == (0, 0)
    # Rule: blank lines are ignored.
    assert solve(["", "  ", "\t"]) == (0, 0)
    # Rule: exact sum of all integers.
    assert solve(["3", "-10", "4"]) == (-3, 3)
    # Rule: maximum prefix sum, empty prefix counts (never less than 0).
    assert solve(["-5", "-3"]) == (-8, 0)
    # Rule: prefix max considers intermediate prefixes.
    assert solve(["1", "-10", "5"]) == (-4, 1)
    assert solve(["-1", "5", "-10", "20"]) == (14, 14)
    # Rule: blank lines interspersed are ignored.
    assert solve(["3", "", "-10", "  ", "4"]) == (-3, 3)
    # Rule: sums must be exact (can exceed 64 bits).
    big = 10 ** 18
    n = 100000
    lines_big = [str(big)] * n
    total, best = solve(lines_big)
    assert total == big * n
    assert best == big * n
    # Negative big values.
    lines_neg = [str(-big)] * n
    total, best = solve(lines_neg)
    assert total == -big * n
    assert best == 0
    # Prefix max with large values.
    assert solve([str(big), str(-big), str(big)]) == (big, big)
    # Single element.
    assert solve(["7"]) == (7, 7)
    assert solve(["-7"]) == (-7, 0)
    # Leading/trailing whitespace around numbers.
    assert solve(["  3  ", "\t-10\n", "4"]) == (-3, 3)


def main():
    data = sys.stdin.read().splitlines()
    total, best = solve(data)
    sys.stdout.write(f"{total}\n{best}\n")


if __name__ == "__main__":
    selftest()
    main()
