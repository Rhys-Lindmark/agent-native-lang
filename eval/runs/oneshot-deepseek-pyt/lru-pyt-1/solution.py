import sys


def solve(data: str) -> str:
    lines = data.splitlines()
    if not lines:
        return ""
    capacity = int(lines[0].strip())
    # Use a dict preserving insertion order as the LRU structure.
    cache = {}
    out = []

    def touch(key):
        # Move key to the most-recently-used end.
        value = cache.pop(key)
        cache[key] = value

    for line in lines[1:]:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if parts[0] == "GET":
            k = parts[1]
            if k in cache:
                out.append(str(cache[k]))
                touch(k)
            else:
                out.append("-1")
        elif parts[0] == "PUT":
            k = parts[1]
            v = parts[2]
            if capacity == 0:
                continue
            if k in cache:
                cache.pop(k)
            cache[k] = v
            if len(cache) > capacity:
                # Evict least recently used (first inserted).
                lru = next(iter(cache))
                del cache[lru]
    return "\n".join(out)


def selftest():
    # Rule: GET on missing key prints -1.
    assert solve("2\nGET x\n") == "-1"

    # Rule: PUT then GET returns stored value.
    assert solve("2\nPUT a 1\nGET a\n") == "1"

    # Rule: GET hit makes key most recently used.
    # With capacity 2: PUT a, PUT b, GET a (a becomes MRU), PUT c evicts b.
    assert solve("2\nPUT a 1\nPUT b 2\nGET a\nPUT c 3\nGET b\nGET c\n") == "1\n-1\n3"

    # Rule: PUT overwrites old value.
    assert solve("2\nPUT a 1\nPUT a 2\nGET a\n") == "2"

    # Rule: overwriting also makes it most recently used.
    # PUT a, PUT b, PUT a 9 (a MRU), PUT c evicts b.
    assert solve("2\nPUT a 1\nPUT b 2\nPUT a 9\nPUT c 3\nGET b\nGET a\nGET c\n") == "-1\n9\n3"

    # Rule: capacity 0 stores nothing.
    assert solve("0\nPUT a 1\nGET a\n") == "-1"

    # Rule: capacity 0, multiple operations.
    assert solve("0\nPUT a 1\nPUT b 2\nGET a\nGET b\n") == "-1\n-1"

    # Rule: capacity 1 evicts previous on each new PUT.
    assert solve("1\nPUT a 1\nPUT b 2\nGET a\nGET b\n") == "-1\n2"

    # Rule: capacity 1, GET refreshes MRU (only one key, still evicted on new PUT).
    assert solve("1\nPUT a 1\nGET a\nPUT b 2\nGET a\nGET b\n") == "1\n-1\n2"

    # Rule: PUT prints nothing.
    assert solve("2\nPUT a 1\nPUT b 2\n") == ""

    # Rule: empty input after capacity yields empty output.
    assert solve("5\n") == ""

    # Rule: value tokens can be arbitrary non-space strings.
    assert solve("2\nPUT k hello\nGET k\n") == "hello"

    # Rule: many operations with eviction order.
    data = "3\nPUT a 1\nPUT b 2\nPUT c 3\nGET a\nPUT d 4\nGET b\nGET c\nGET a\nGET d\n"
    # After GET a, order is b, c, a. PUT d evicts b. Then c, a, d remain.
    assert solve(data) == "1\n-1\n3\n1\n4"

    # Rule: LRU eviction picks least recently used, not first inserted, after GETs.
    data = "2\nPUT a 1\nPUT b 2\nGET b\nPUT c 3\nGET a\nGET b\nGET c\n"
    # GET b makes b MRU, so a is LRU; PUT c evicts a.
    assert solve(data) == "2\n-1\n2\n3"

    # Rule: overwriting an existing key should not increase size or evict others.
    data = "2\nPUT a 1\nPUT b 2\nPUT a 5\nGET a\nGET b\n"
    assert solve(data) == "5\n2"

    # Rule: capacity larger than number of keys never evicts.
    assert solve("100\nPUT a 1\nPUT b 2\nGET a\nGET b\n") == "1\n2"


if __name__ == "__main__":
    data = sys.stdin.read()
    result = solve(data)
    if result:
        sys.stdout.write(result + "\n")
