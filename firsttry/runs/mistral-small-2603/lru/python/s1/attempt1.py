import sys
from collections import OrderedDict

def main():
    data = sys.stdin.read().splitlines()
    if not data:
        return

    try:
        capacity = int(data[0].strip())
    except ValueError:
        return

    cache = OrderedDict()
    output_lines = []

    for line in data[1:]:
        line = line.strip()
        if not line:
            continue

        parts = line.split()
        if not parts:
            continue

        command = parts[0]
        if command == "GET":
            if len(parts) != 2:
                continue
            key = parts[1]
            if key in cache:
                # Move to end to mark as most recently used
                value = cache.pop(key)
                cache[key] = value
                output_lines.append(value)
            else:
                output_lines.append("-1")
        elif command == "PUT":
            if len(parts) != 3:
                continue
            key = parts[1]
            value = parts[2]
            if capacity > 0:
                if key in cache:
                    cache.pop(key)
                cache[key] = value
                # Evict LRU if over capacity
                while len(cache) > capacity:
                    cache.popitem(last=False)
        # Ignore unknown commands

    print("\n".join(output_lines))

if __name__ == "__main__":
    main()
