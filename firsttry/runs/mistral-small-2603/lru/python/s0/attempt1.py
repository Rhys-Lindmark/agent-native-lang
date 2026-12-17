import sys
from collections import OrderedDict

def main():
    data = sys.stdin.read().splitlines()
    if not data:
        return

    try:
        capacity = int(data[0].strip())
    except ValueError:
        print("ERR", file=sys.stderr)
        return

    cache = OrderedDict()
    index = 1
    while index < len(data):
        line = data[index].strip()
        index += 1
        if not line:
            continue

        parts = line.split()
        if not parts:
            continue

        command = parts[0]
        if command == "GET":
            if len(parts) != 2:
                print("ERR", file=sys.stderr)
                continue
            key = parts[1]
            if key in cache:
                value = cache.pop(key)
                cache[key] = value
                print(value)
            else:
                print(-1)
        elif command == "PUT":
            if len(parts) != 3:
                print("ERR", file=sys.stderr)
                continue
            key, value = parts[1], parts[2]
            if capacity == 0:
                continue
            if key in cache:
                cache.pop(key)
            cache[key] = value
            if len(cache) > capacity:
                cache.popitem(last=False)
        else:
            print("ERR", file=sys.stderr)

if __name__ == "__main__":
    main()
