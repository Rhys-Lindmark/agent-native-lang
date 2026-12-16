import sys

def main():
    data = sys.stdin.buffer.read().split()
    total = 0
    prefix = 0
    best = 0
    for tok in data:
        x = int(tok)
        total += x
        prefix += x
        if prefix > best:
            best = prefix
    sys.stdout.write(str(total) + "\n" + str(best) + "\n")

if __name__ == "__main__":
    main()
