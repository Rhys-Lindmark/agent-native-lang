import sys


def main() -> None:
    data = sys.stdin.buffer.read().decode()
    total = 0
    prefix = 0
    best = 0
    for line in data.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            x = int(line)
        except ValueError:
            print("ERR")
            return
        total += x
        prefix += x
        if prefix > best:
            best = prefix
    print(total)
    print(best)


if __name__ == "__main__":
    main()
