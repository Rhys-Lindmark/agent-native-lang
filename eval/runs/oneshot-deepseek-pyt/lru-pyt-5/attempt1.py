import sys
from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.data = OrderedDict()

    def get(self, key: str):
        if key not in self.data:
            return -1
        self.data.move_to_end(key)
        return self.data[key]

    def put(self, key: str, value: str) -> None:
        if self.capacity == 0:
            return
        if key in self.data:
            self.data[key] = value
            self.data.move_to_end(key)
        else:
            self.data[key] = value
            if len(self.data) > self.capacity:
                self.data.popitem(last=False)


def process(lines):
    """Process input lines (iterable of strings), return list of output strings."""
    it = iter(lines)
    try:
        first = next(it)
    except StopIteration:
        return []
    capacity = int(first.strip())
    cache = LRUCache(capacity)
    out = []
    for line in it:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        cmd = parts[0]
        if cmd == "GET":
            k = parts[1]
            out.append(str(cache.get(k)))
        elif cmd == "PUT":
            k = parts[1]
            v = parts[2]
            cache.put(k, v)
    return out


def selftest():
    # Rule: capacity 0 never stores anything.
    assert process(["0", "PUT a 1", "GET a"]) == ["-1"]
    assert process(["0", "PUT a 1", "PUT b 2", "GET a", "GET b"]) == ["-1", "-1"]

    # Rule: GET on missing key returns -1.
    assert process(["5", "GET x"]) == ["-1"]

    # Rule: PUT then GET returns value.
    assert process(["5", "PUT a 1", "GET a"]) == ["1"]

    # Rule: PUT overwrites old value.
    assert process(["5", "PUT a 1", "PUT a 2", "GET a"]) == ["2"]

    # Rule: GET hit makes key most recently used.
    # capacity 2: put a, put b, get a (a is MRU), put c -> evict b
    assert process([
        "2", "PUT a 1", "PUT b 2", "GET a", "PUT c 3", "GET b", "GET c"
    ]) == ["1", "-1", "3"]

    # Rule: PUT makes key most recently used (update existing).
    # capacity 2: put a, put b, put a (a MRU), put c -> evict b
    assert process([
        "2", "PUT a 1", "PUT b 2", "PUT a 9", "PUT c 3", "GET b", "GET a", "GET c"
    ]) == ["-1", "9", "3"]

    # Rule: eviction removes least recently used when exceeding capacity.
    # capacity 1: put a, put b -> evict a
    assert process(["1", "PUT a 1", "PUT b 2", "GET a", "GET b"]) == ["-1", "2"]

    # Rule: PUT prints nothing.
    assert process(["3", "PUT a 1", "PUT b 2", "PUT c 3"]) == []

    # Rule: order of eviction with multiple puts.
    # capacity 2: put a, put b, put c -> evict a; get a -> -1; get b -> 2
    assert process([
        "2", "PUT a 1", "PUT b 2", "PUT c 3", "GET a", "GET b", "GET c"
    ]) == ["-1", "2", "3"]

    # Edge: empty input (no lines) -> no output.
    assert process([]) == []

    # Edge: capacity line only -> no output.
    assert process(["5"]) == []

    # Edge: GET refreshes LRU order across multiple accesses.
    # capacity 3: put a,b,c; get a; get b; put d -> evict c
    assert process([
        "3", "PUT a 1", "PUT b 2", "PUT c 3",
        "GET a", "GET b", "PUT d 4",
        "GET c", "GET a", "GET b", "GET d"
    ]) == ["1", "2", "-1", "1", "2", "4"]

    # Edge: large capacity never evicts.
    lines = ["100000"] + [f"PUT k{i} {i}" for i in range(100)] + [f"GET k{i}" for i in range(100)]
    out = process(lines)
    assert out == [str(i) for i in range(100)]

    # Edge: repeated GET on same key stays cached.
    assert process(["1", "PUT a 1", "GET a", "GET a", "GET a"]) == ["1", "1", "1"]

    # Edge: overwriting does not change size for eviction purposes.
    # capacity 1: put a, put a, put b -> evict a
    assert process(["1", "PUT a 1", "PUT a 2", "PUT b 3", "GET a", "GET b"]) == ["-1", "3"]


def main():
    data = sys.stdin.read().splitlines()
    out = process(data)
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
