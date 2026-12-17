import sys


def sum_and_max_prefix(nums):
    total = 0
    running = 0
    best = 0
    for x in nums:
        total += x
        running += x
        if running > best:
            best = running
    return total, best


def parse_input(text):
    nums = []
    for line in text.splitlines():
        line = line.strip()
        if line == "":
            continue
        nums.append(int(line))
    return nums


def selftest():
    # Empty input
    assert sum_and_max_prefix([]) == (0, 0)
    # Example
    assert sum_and_max_prefix([3, -10, 4]) == (-3, 3)
    # All positive
    assert sum_and_max_prefix([1, 2, 3]) == (6, 6)
    # All negative -> empty prefix counts, so max is 0
    assert sum_and_max_prefix([-1, -2, -3]) == (-6, 0)
    # Single zero
    assert sum_and_max_prefix([0]) == (0, 0)
    # Single negative
    assert sum_and_max_prefix([-5]) == (-5, 0)
    # Single positive
    assert sum_and_max_prefix([5]) == (5, 5)
    # Prefix max occurs before end
    assert sum_and_max_prefix([10, -20, 5]) == (-5, 10)
    # Exact big sums beyond 64 bits
    big = 10**18
    n = 100000
    nums = [big] * n
    total, best = sum_and_max_prefix(nums)
    assert total == big * n
    assert best == big * n
    # Mixed big values
    nums2 = [big, -big, big, -big]
    assert sum_and_max_prefix(nums2) == (0, big)
    # Parsing ignores blank lines
    assert parse_input("3\n\n-10\n\n\n4\n") == [3, -10, 4]
    assert parse_input("") == []
    assert parse_input("\n\n\n") == []
    # Parsing handles whitespace and signs
    assert parse_input("  -7  \n+2\n") == [-7, 2]


def main():
    data = sys.stdin.read()
    nums = parse_input(data)
    total, best = sum_and_max_prefix(nums)
    sys.stdout.write(str(total) + "\n" + str(best) + "\n")


if __name__ == "__main__":
    main()
