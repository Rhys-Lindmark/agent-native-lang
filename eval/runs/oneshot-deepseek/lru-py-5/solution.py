import sys
from collections import OrderedDict


def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    idx = 0
    capacity = int(data[idx])
    idx += 1

    cache = OrderedDict()
    out = []

    n = len(data)
    while idx < n:
        op = data[idx]
        idx += 1
        if op == b'GET':
            key = data[idx]
            idx += 1
            if key in cache:
                val = cache.pop(key)
                cache[key] = val
                out.append(val)
            else:
                out.append(b'-1')
        else:  # PUT
            key = data[idx]
            val = data[idx + 1]
            idx += 2
            if capacity == 0:
                continue
            if key in cache:
                cache.pop(key)
            cache[key] = val
            if len(cache) > capacity:
                cache.popitem(last=False)

    sys.stdout.buffer.write(b'\n'.join(out))
    if out:
        sys.stdout.buffer.write(b'\n')


if __name__ == '__main__':
    main()
