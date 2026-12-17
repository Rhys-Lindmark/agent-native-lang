import sys
from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.data = OrderedDict()

    def get(self, key):
        if key not in self.data:
            return -1
        self.data.move_to_end(key)
        return self.data[key]

    def put(self, key, value):
        if self.capacity == 0:
            return
        if key in self.data:
            self.data.move_to_end(key)
        self.data[key] = value
        if len(self.data) > self.capacity:
            self.data.popitem(last=False)


def process(lines):
    out = []
    it = iter(lines)
    try:
        cap_line = next(it)
    except StopIteration:
        return out
    capacity = int(cap_line.strip())
    cache = LRUCache(capacity)
    for line in it:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if parts[0] == "GET":
            out.append(str(cache.get(parts[1])))
        elif parts[0] == "PUT":
            cache.put(parts[1], parts[2])
    return out


def selftest():
    # Rule: capacity can be 0; nothing stored, GET returns -1
    assert process(["0", "PUT a 1", "GET a"]) == ["-1"]

    # Rule: GET on missing key returns -1
    assert process(["2", "GET x"]) == ["-1"]

    # Rule: PUT then GET returns stored value
    assert process(["2", "PUT a 1", "GET a"]) == ["1"]

    # Rule: GET hit makes key most recently used
    assert process([
        "2", "PUT a 1", "PUT b 2", "GET a", "PUT c 3", "GET b", "GET c"
    ]) == ["1", "-1", "3"]

    # Rule: PUT overwrite updates value and refreshes recency
    assert process([
        "2", "PUT a 1", "PUT b 2", "PUT a 10", "PUT c 3", "GET a", "GET b", "GET c"
    ]) == ["10", "-1", "3"]

    # Rule: eviction removes least recently used
    assert process([
        "3", "PUT a 1", "PUT b 2", "PUT c 3", "PUT d 4", "GET a", "GET b", "GET c", "GET d"
    ]) == ["-1", "2", "3", "4"]

    # Rule: PUT prints nothing
    assert process(["1", "PUT a 1", "PUT b 2"]) == []

    # Rule: GET after eviction returns -1
    assert process(["1", "PUT a 1", "PUT b 2", "GET a"]) == ["-1"]

    # Edge: empty input (only capacity)
    assert process(["5"]) == []

    # Edge: capacity 1 repeated puts
    assert process(["1", "PUT a 1", "PUT a 2", "GET a"]) == ["2"]

    # Edge: GET refreshes recency preventing eviction
    assert process([
        "2", "PUT a 1", "PUT b 2", "GET a", "PUT c 3", "GET a"
    ]) == ["1", "1"]

    # Edge: many operations
    assert process([
        "2", "PUT a 1", "PUT b 2", "GET a", "PUT c 3", "GET b", "GET c", "PUT d 4", "GET a", "GET c", "GET d"
    ]) == ["1", "-1", "3", "-1", "3", "4"]


def main():
    lines = sys.stdin.read().splitlines()
    out = process(lines)
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
