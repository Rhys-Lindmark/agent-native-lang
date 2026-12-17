import sys
from collections import OrderedDict


def solve(lines):
    it = iter(lines)
    try:
        first = next(it)
    except StopIteration:
        return []
    capacity = int(first.strip())
    cache = OrderedDict()
    out = []
    for line in it:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        op = parts[0]
        if op == "GET":
            k = parts[1]
            if k in cache:
                v = cache[k]
                cache.move_to_end(k)
                out.append(str(v))
            else:
                out.append("-1")
        elif op == "PUT":
            k = parts[1]
            v = parts[2]
            if capacity == 0:
                continue
            if k in cache:
                cache[k] = v
                cache.move_to_end(k)
            else:
                cache[k] = v
                if len(cache) > capacity:
                    cache.popitem(last=False)
    return out


def selftest():
    # Rule: GET of missing key prints -1
    assert solve(["1", "GET a"]) == ["-1"]
    # Rule: PUT then GET returns value
    assert solve(["1", "PUT a 5", "GET a"]) == ["5"]
    # Rule: GET hit makes key most recently used
    assert solve(["2", "PUT a 1", "PUT b 2", "GET a", "PUT c 3", "GET b"]) == ["1", "-1"]
    # Rule: PUT overwrite updates value and refreshes recency
    assert solve(["2", "PUT a 1", "PUT b 2", "PUT a 9", "PUT c 3", "GET b"]) == ["-1"]
    assert solve(["2", "PUT a 1", "PUT b 2", "PUT a 9", "PUT c 3", "GET a"]) == ["9"]
    # Rule: eviction removes least recently used
    assert solve(["2", "PUT a 1", "PUT b 2", "PUT c 3", "GET a", "GET b", "GET c"]) == ["-1", "2", "3"]
    # Rule: capacity 0 stores nothing
    assert solve(["0", "PUT a 1", "GET a"]) == ["-1"]
    # Rule: capacity 0 with many puts
    assert solve(["0", "PUT a 1", "PUT b 2", "GET a", "GET b"]) == ["-1", "-1"]
    # Example from task
    assert solve([
        "2",
        "PUT a 1",
        "PUT b 2",
        "GET a",
        "PUT c 3",
        "GET b",
        "GET c",
    ]) == ["1", "-1", "3"]
    # Rule: GET updates recency even without eviction
    assert solve(["3", "PUT a 1", "PUT b 2", "PUT c 3", "GET a", "PUT d 4", "GET b"]) == ["1", "-1"]
    # Rule: PUT of existing key when full does not evict
    assert solve(["2", "PUT a 1", "PUT b 2", "PUT a 3", "GET b", "GET a"]) == ["2", "3"]
    # Rule: empty input after capacity
    assert solve(["5"]) == []
    # Rule: capacity 1
    assert solve(["1", "PUT a 1", "PUT b 2", "GET a", "GET b"]) == ["-1", "2"]
    # Rule: multiple GETs on same key
    assert solve(["1", "PUT a 1", "GET a", "GET a"]) == ["1", "1"]
    # Rule: PUT prints nothing
    assert solve(["2", "PUT a 1", "PUT b 2"]) == []
    # Rule: eviction order after GET refresh
    assert solve(["2", "PUT a 1", "PUT b 2", "GET a", "PUT c 3", "GET a", "GET b", "GET c"]) == ["1", "1", "-1", "3"]


if __name__ == "__main__":
    data = sys.stdin.read().splitlines()
    result = solve(data)
    if result:
        sys.stdout.write("\n".join(result) + "\n")
