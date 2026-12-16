import sys

def main():
    total = 0
    prefix = 0
    best = 0
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        total += int(line)
        prefix += int(line)
        if prefix > best:
            best = prefix
    print(total)
    print(best)

if __name__ == "__main__":
    main()
