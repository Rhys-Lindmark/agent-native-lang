import sys
from collections import OrderedDict

def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    idx = 0
    try:
        C = int(data[idx])
    except (ValueError, IndexError):
        print("ERR")
        return
    idx += 1
    if C < 0:
        print("ERR")
        return

    cache = OrderedDict()
    out = []

    n = len(data)
    while idx < n:
        cmd = data[idx]
        idx += 1
        if cmd == b'GET':
            if idx >= n:
                out.append("ERR")
                break
            k = data[idx]
            idx += 1
            if k in cache:
                v = cache.pop(k)
                cache[k] = v
                out.append(v.decode())
            else:
                out.append("-1")
        elif cmd == b'PUT':
            if idx + 1 >= n:
                out.append("ERR")
                break
            k = data[idx]
            v = data[idx + 1]
            idx += 2
            if C == 0:
                continue
            if k in cache:
                cache.pop(k)
            cache[k] = v
            if len(cache) > C:
                cache.popitem(last=False)
        else:
            out.append("ERR")
            break

    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")

if __name__ == "__main__":
    main()
