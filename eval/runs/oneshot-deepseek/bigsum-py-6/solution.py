import sys

def main():
    total = 0
    max_prefix = 0
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        x = int(line)
        total += x
        if total > max_prefix:
            max_prefix = total
    sys.stdout.write(f"{total}\n{max_prefix}\n")

if __name__ == "__main__":
    main()
