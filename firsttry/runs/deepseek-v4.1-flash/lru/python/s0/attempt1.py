import sys
from collections import OrderedDict

def main():
    data = sys.stdin.buffer.read().split(b'\n')
    if not data:
        return
    # first non-empty line is capacity? Task says first line is capacity.
    # We'll take first line as capacity.
    first = data[0].strip()
    if not first:
        return
    try:
        capacity = int(first)
    except ValueError:
        print("ERR")
        return
    if capacity < 0:
        print("ERR")
        return

    cache = OrderedDict()
    out = []

    for line in data[1:]:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if not parts:
            continue
        cmd = parts[0]
        if cmd == b'GET':
            if len(parts) != 2:
                out.append("ERR")
                continue
            k = parts[1]
            if k in cache:
                v = cache.pop(k)
                cache[k] = v
                out.append(v.decode() if isinstance(v, bytes) else str(v))
            else:
                out.append("-1")
        elif cmd == b'PUT':
            if len(parts) != 3:
                out.append("ERR")
                continue
            k = parts[1]
            v = parts[2]
            if capacity == 0:
                # nothing stored
                continue
            if k in cache:
                cache.pop(k)
            cache[k] = v
            if len(cache) > capacity:
                cache.popitem(last=False)
        else:
            out.append("ERR")

    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")

if __name__ == "__main__":
    main()
