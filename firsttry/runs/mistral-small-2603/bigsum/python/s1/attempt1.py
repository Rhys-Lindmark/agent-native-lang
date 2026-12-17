import sys

def main():
    total = 0
    max_prefix = 0
    current_prefix = 0

    for line in sys.stdin:
        stripped = line.strip()
        if not stripped:
            continue
        try:
            num = int(stripped)
        except ValueError:
            continue  # Ignore non-integer lines as per "read integers, one per line"

        total += num
        current_prefix += num
        if current_prefix > max_prefix:
            max_prefix = current_prefix

    print(total)
    print(max_prefix)

if __name__ == "__main__":
    main()
