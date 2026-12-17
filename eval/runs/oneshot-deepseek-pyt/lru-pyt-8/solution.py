import sys
from collections import OrderedDict


def solve(data: str) -> str:
    lines = data.splitlines()
    if not lines:
        return ""
    cap = int(lines[0].strip())
    cache = OrderedDict()
    out = []
    for line in lines[1:]:
        if not line.strip():
            continue
        parts = line.split()
        if parts[0] == "GET":
            k = parts[1]
            if k in cache:
                v = cache.pop(k)
                cache[k] = v
                out.append(str(v))
            else:
                out.append("-1")
        elif parts[0] == "PUT":
            k = parts[1]
            v = parts[2]
            if cap == 0:
                continue
            if k in cache:
                cache.pop(k)
            cache[k] = v
            if len(cache) > cap:
                cache.popitem(last=False)
    return "\n".join(out)


def selftest():
    # Basic example
    assert solve("2\nPUT a 1\nPUT b 2\nGET a\nPUT c 3\nGET b\nGET c\n") == "1\n-1\n3"
    # Capacity 0: nothing stored
    assert solve("0\nPUT a 1\nGET a\n") == "-1"
    # GET miss prints -1
    assert solve("3\nGET x\n") == "-1"
    # Overwrite value
    assert solve("2\nPUT a 1\nPUT a 2\nGET a\n") == "2"
    # Eviction order
    assert solve("2\nPUT a 1\nPUT b 2\nPUT c 3\nGET a\nGET b\nGET c\n") == "-1\n2\n3"
    # GET refreshes recency
    assert solve("2\nPUT a 1\nPUT b 2\nGET a\nPUT c 3\nGET b\nGET c\n") == "1\n-1\n3"
    # Empty input
    assert solve("") == ""
    # Single capacity
    assert solve("1\nPUT a 1\nPUT b 2\nGET a\nGET b\n") == "-1\n2"
    # Overwrite doesn't increase size / evict
    assert solve("2\nPUT a 1\nPUT b 2\nPUT a 3\nGET b\nGET a\n") == "2\n3"
    # GET on empty then PUT
    assert solve("1\nGET a\nPUT a 5\nGET a\n") == "-1\n5"
    # Large capacity no eviction
    assert solve("100000\nPUT a 1\nPUT b 2\nGET a\nGET b\n") == "1\n2"
    # Eviction with repeated GET on LRU
    assert solve("2\nPUT a 1\nPUT b 2\nGET a\nGET b\nPUT c 3\nGET a\nGET b\nGET c\n") == "1\n2\n-1\n2\n3"
    # PUT same key many times
    assert solve("2\nPUT a 1\nPUT a 2\nPUT a 3\nGET a\n") == "3"
    # Mixed
    assert solve("3\nPUT x 10\nPUT y 20\nGET x\nPUT z 30\nPUT w 40\nGET y\nGET z\nGET w\n") == "10\n-1\n30\n40"


def main():
    data = sys.stdin.read()
    result = solve(data)
    if result:
        sys.stdout.write(result + "\n")


if __name__ == "__main__":
    main()
