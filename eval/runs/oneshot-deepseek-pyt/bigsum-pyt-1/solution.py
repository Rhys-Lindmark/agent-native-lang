import sys

def compute(ints):
    total = 0
    best_prefix = 0
    prefix = 0
    for x in ints:
        total += x
        prefix += x
        if prefix > best_prefix:
            best_prefix = prefix
    return total, best_prefix

def selftest():
    # empty input
    assert compute([]) == (0, 0)
    # single positive
    assert compute([5]) == (5, 5)
    # single negative
    assert compute([-5]) == (-5, 0)
    # example
    assert compute([3, -10, 4]) == (-3, 3)
    # empty prefix counts, never less than 0
    assert compute([-1, -2, -3]) == (-6, 0)
    # large values exceeding 64 bits
    big = 10**18
    assert compute([big, big, big]) == (3 * big, 3 * big)
    assert compute([-big, big, big]) == (big, big)
    # prefix max in middle: prefixes are 1, 3, -7, -2 -> max 3
    assert compute([1, 2, -10, 5]) == (-2, 3)
    # zeros
    assert compute([0, 0, 0]) == (0, 0)
    # exactness with many small values
    assert compute([1] * 100000) == (100000, 100000)

def main():
    data = sys.stdin.buffer.read().decode()
    ints = []
    for line in data.splitlines():
        line = line.strip()
        if not line:
            continue
        ints.append(int(line))
    total, best_prefix = compute(ints)
    sys.stdout.write(str(total) + "\n" + str(best_prefix) + "\n")

if __name__ == "__main__":
    selftest()
    main()
