import sys

def main():
    total = 0
    prefix = 0
    max_prefix = 0
    data = sys.stdin.buffer.read().split()
    for tok in data:
        x = int(tok)
        total += x
        prefix += x
        if prefix > max_prefix:
            max_prefix = prefix
    sys.stdout.write(f"{total}\n{max_prefix}\n")

if __name__ == "__main__":
    main()
