import sys
import math

def main():
    lines = sys.stdin.read().splitlines()
    numbers = []
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped == '':
            continue
        if not stripped.lstrip('-').isdigit():
            print(f"ERR {i}")
            sys.exit(0)
        num = int(stripped)
        if num < -1000000000 or num > 1000000000:
            print(f"ERR {i}")
            sys.exit(0)
        numbers.append(num)

    if not numbers:
        print("EMPTY")
        sys.exit(0)

    numbers.sort()
    count = len(numbers)
    total = sum(numbers)

    # Sum
    print(f"sum {total}")

    # Min and Max
    min_val = numbers[0]
    max_val = numbers[-1]
    print(f"min {min_val} max {max_val}")

    # Median (lower median)
    median = numbers[(count - 1) // 2]
    print(f"median {median}")

    # Mean as reduced fraction
    def gcd(a, b):
        while b:
            a, b = b, a % b
        return a

    if total == 0:
        print("mean 0/1")
        return

    sign = -1 if total < 0 else 1
    abs_total = abs(total)
    g = gcd(abs_total, count)
    p = sign * (abs_total // g)
    q = count // g
    print(f"mean {p}/{q}")

if __name__ == "__main__":
    main()
