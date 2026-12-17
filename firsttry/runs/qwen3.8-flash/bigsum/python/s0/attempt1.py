import sys

def main():
    total_sum = 0
    current_prefix = 0
    max_prefix = 0
    
    for line in sys.stdin:
        stripped = line.strip()
        if not stripped:
            continue
        try:
            x = int(stripped)
        except ValueError:
            print("ERR")
            sys.exit(0)
        
        total_sum += x
        current_prefix += x
        if current_prefix > max_prefix:
            max_prefix = current_prefix
    
    print(total_sum)
    print(max_prefix)

if __name__ == "__main__":
    main()
