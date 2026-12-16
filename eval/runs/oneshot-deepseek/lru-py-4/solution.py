import sys

def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    idx = 0
    capacity = int(data[idx]); idx += 1

    # Ordered dict-like using dict (insertion order preserved in 3.7+)
    cache = {}
    out = []

    n = len(data)
    while idx < n:
        cmd = data[idx]; idx += 1
        if cmd == b'GET':
            key = data[idx]; idx += 1
            if key in cache:
                val = cache.pop(key)
                cache[key] = val
                out.append(val)
            else:
                out.append(b'-1')
        elif cmd == b'PUT':
            key = data[idx]; idx += 1
            val = data[idx]; idx += 1
            if capacity == 0:
                continue
            if key in cache:
                cache.pop(key)
            cache[key] = val
            if len(cache) > capacity:
                # evict least recently used (first inserted)
                oldest = next(iter(cache))
                del cache[oldest]
        else:
            # unknown command; ignore
            pass

    sys.stdout.buffer.write(b'\n'.join(out))
    if out:
        sys.stdout.buffer.write(b'\n')

if __name__ == '__main__':
    main()
