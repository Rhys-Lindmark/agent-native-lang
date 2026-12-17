import sys
import math
from fractions import Fraction

def main():
    lines = sys.stdin.read().splitlines()
    numbers = []
    for idx, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped == '':
            continue
        if stripped[0] == '-':
            rest = stripped[1:]
        else:
            rest = stripped
        if rest == '' or not rest.isdigit():
            print(f"ERR {idx}")
            return
        num_str = rest
        if stripped[0] == '-':
            num_str = '-' + num_str
        try:
            val = int(num_str)
        except Exception:
            print(f"ERR {idx}")
            return
        if val < -1000000000 or val > 1000000000:
            print(f"ERR {idx}")
            return
        numbers.append(val)
    if not numbers:
        print("EMPTY")
        return
    numbers.sort()
    total = sum(numbers)
    min_val = numbers[0]
    max_val = numbers[-1]
    n = len(numbers)
    median = numbers[(n - 1) // 2]
    mean = Fraction(total, n)
    print(f"sum {total}")
    print(f"min {min_val} max {max_val}")
    print(f"median {median}")
    print(f"mean {mean.numerator}/{mean.denominator}")

if __name__ == '__main__':
    main()
