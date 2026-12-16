import sys


def main() -> None:
    total = 0
    prefix = 0
    best = 0

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        x = int(line)
        total += x
        prefix += x
        if prefix > best:
            best = prefix

    sys.stdout.write(f"{total}\n{best}\n")


if __name__ == "__main__":
    main()
