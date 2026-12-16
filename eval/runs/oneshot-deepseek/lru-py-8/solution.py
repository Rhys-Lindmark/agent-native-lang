import sys
from collections import OrderedDict

def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    idx = 0
    capacity = int(data[idx]); idx += 1

    cache = OrderedDict()
    out = []

    n = len(data)
    while idx < n:
        cmd = data[idx]; idx += 1
        if cmd == b'GET':
            k = data[idx]; idx += 1
            if k in cache:
                v = cache.pop(k)
                cache[k] = v
                out.append(v)
            else:
                out.append(b'-1')
        elif cmd == b'PUT':
            k = data[idx]; idx += 1
            v = data[idx]; idx += 1
            if capacity == 0:
                continue
            if k in cache:
                cache.pop(k)
            cache[k] = v
            if len(cache) > capacity:
                cache.popitem(last=False)
        else:
            # Unknown token; skip safely
            pass

    sys.stdout.buffer.write(b'\n'.join(out))
    if out:
        sys.stdout.buffer.write(b'\n')

if __name__ == "__main__":
    main()
