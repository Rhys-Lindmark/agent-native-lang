import sys

def main():
    total_sum = 0
    max_prefix_sum = 0
    current_prefix_sum = 0

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            x = int(line)
        except ValueError:
            # Ignore non-integer lines as per problem statement (only integers)
            continue
        total_sum += x
        current_prefix_sum += x
        if current_prefix_sum > max_prefix_sum:
            max_prefix_sum = current_prefix_sum

    print(total_sum)
    print(max_prefix_sum)

if __name__ == "__main__":
    main()
