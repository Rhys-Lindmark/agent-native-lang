import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    total = 0
    prefix = 0
    best = 0
    for token in data:
        x = int(token)
        total += x
        prefix += x
        if prefix > best:
            best = prefix
    sys.stdout.write(f"{total}\n{best}\n")


if __name__ == "__main__":
    main()
