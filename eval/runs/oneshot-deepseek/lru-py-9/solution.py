import sys
from collections import OrderedDict


def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return

    capacity = int(data[0])
    cache = OrderedDict()
    out = []

    i = 1
    n = len(data)
    while i < n:
        op = data[i]
        i += 1
        if op == b"GET":
            key = data[i]
            i += 1
            if key in cache:
                cache.move_to_end(key)
                out.append(cache[key])
            else:
                out.append(b"-1")
        elif op == b"PUT":
            key = data[i]
            value = data[i + 1]
            i += 2
            if capacity > 0:
                if key in cache:
                    cache.move_to_end(key)
                cache[key] = value
                if len(cache) > capacity:
                    cache.popitem(last=False)

    if out:
        sys.stdout.buffer.write(b"\n".join(out) + b"\n")


if __name__ == "__main__":
    main()
