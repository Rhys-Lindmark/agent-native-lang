import sys


def solve(lines):
    """Process input lines and return output lines."""
    out = []
    if not lines:
        return out
    first = lines[0].strip()
    if first == "":
        return out
    capacity = int(first)
    cache = {}  # key -> value
    # We track recency using an ordered structure. Use dict + explicit order list
    # via a simple approach: maintain order list of keys (LRU at front).
    # For efficiency with up to large ops, use a doubly linked list via dict.
    # Simpler: use collections.OrderedDict-like manual implementation.
    # Since stdlib only, OrderedDict is fine (collections is stdlib).
    from collections import OrderedDict
    od = OrderedDict()

    for line in lines[1:]:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if parts[0] == "GET":
            k = parts[1]
            if k in od:
                v = od.pop(k)
                od[k] = v  # move to end (most recent)
                out.append(str(v))
            else:
                out.append("-1")
        elif parts[0] == "PUT":
            k = parts[1]
            v = parts[2]
            if capacity == 0:
                continue
            if k in od:
                od.pop(k)
            od[k] = v
            if len(od) > capacity:
                od.popitem(last=False)  # evict LRU (front)
    return out


def selftest():
    # Rule: GET miss prints -1
    assert solve(["2", "GET a"]) == ["-1"]

    # Rule: PUT then GET returns value
    assert solve(["2", "PUT a 1", "GET a"]) == ["1"]

    # Rule: GET hit makes key most recently used
    # capacity 2: PUT a, PUT b, GET a (a becomes MRU), PUT c evicts b
    assert solve([
        "2",
        "PUT a 1",
        "PUT b 2",
        "GET a",
        "PUT c 3",
        "GET b",
        "GET c",
    ]) == ["1", "-1", "3"]

    # Rule: PUT overwrites old value
    assert solve(["2", "PUT a 1", "PUT a 5", "GET a"]) == ["5"]

    # Rule: PUT overwrite makes key MRU
    # cap 2: PUT a, PUT b, PUT a 9 (a MRU), PUT c evicts b
    assert solve([
        "2",
        "PUT a 1",
        "PUT b 2",
        "PUT a 9",
        "PUT c 3",
        "GET b",
        "GET a",
        "GET c",
    ]) == ["-1", "9", "3"]

    # Rule: eviction of LRU when exceeding capacity
    assert solve([
        "1",
        "PUT a 1",
        "PUT b 2",
        "GET a",
        "GET b",
    ]) == ["-1", "2"]

    # Rule: capacity 0 stores nothing
    assert solve([
        "0",
        "PUT a 1",
        "GET a",
        "PUT b 2",
        "GET b",
    ]) == ["-1", "-1"]

    # Rule: PUT prints nothing
    assert solve(["2", "PUT a 1", "PUT b 2"]) == []

    # Rule: GET hit refreshes recency repeatedly
    # cap 2: a, b -> GET a -> GET a -> PUT c evicts b
    assert solve([
        "2",
        "PUT a 1",
        "PUT b 2",
        "GET a",
        "GET a",
        "PUT c 3",
        "GET b",
        "GET a",
        "GET c",
    ]) == ["1", "1", "-1", "1", "3"]

    # Edge: empty input beyond capacity
    assert solve(["5"]) == []

    # Edge: tokens without spaces, values as tokens
    assert solve(["2", "PUT x 10", "PUT y 20", "GET x", "GET y"]) == ["10", "20"]


def main():
    data = sys.stdin.read().splitlines()
    result = solve(data)
    if result:
        sys.stdout.write("\n".join(result) + "\n")


if __name__ == "__main__":
    main()
