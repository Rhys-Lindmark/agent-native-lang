import sys
from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = OrderedDict()

    def get(self, key):
        if key not in self.cache:
            return -1
        # Move to most recently used position
        self.cache.move_to_end(key)
        return self.cache[key]

    def put(self, key, value):
        if self.capacity == 0:
            return
        if key in self.cache:
            # Overwrite, move to most recently used
            self.cache[key] = value
            self.cache.move_to_end(key)
        else:
            if len(self.cache) >= self.capacity:
                # Evict least recently used (first item)
                self.cache.popitem(last=False)
            self.cache[key] = value


def run_commands(capacity: int, commands: list) -> list:
    """Process commands and return list of outputs."""
    cache = LRUCache(capacity)
    outputs = []
    for cmd in commands:
        parts = cmd.split()
        if not parts:
            continue
        op = parts[0]
        if op == "GET":
            key = parts[1]
            outputs.append(str(cache.get(key)))
        elif op == "PUT":
            key = parts[1]
            value = parts[2]
            cache.put(key, value)
    return outputs


def selftest():
    # Rule: GET on missing key returns -1
    assert run_commands(2, ["GET a"]) == ["-1"]

    # Rule: PUT then GET returns stored value
    assert run_commands(2, ["PUT a 1", "GET a"]) == ["1"]

    # Rule: PUT overwrites old value
    assert run_commands(2, ["PUT a 1", "PUT a 2", "GET a"]) == ["2"]

    # Rule: GET hit makes key most recently used (eviction order changes)
    # With capacity 2: put a, put b, get a -> a is MRU, so put c evicts b
    assert run_commands(
        2, ["PUT a 1", "PUT b 2", "GET a", "PUT c 3", "GET b", "GET c"]
    ) == ["1", "-1", "3"]

    # Rule: eviction of LRU when over capacity
    # put a, put b, put c -> a evicted (LRU)
    assert run_commands(
        2, ["PUT a 1", "PUT b 2", "PUT c 3", "GET a", "GET b", "GET c"]
    ) == ["-1", "2", "3"]

    # Rule: PUT on existing key when at capacity should not evict
    # capacity 2: put a, put b, put a 9 -> no eviction; get b still 2
    assert run_commands(
        2, ["PUT a 1", "PUT b 2", "PUT a 9", "GET b", "GET a"]
    ) == ["2", "9"]

    # Rule: capacity 0 never stores anything
    assert run_commands(
        0, ["PUT a 1", "GET a", "PUT b 2", "GET b"]
    ) == ["-1", "-1"]

    # Rule: capacity 0 with GET only
    assert run_commands(0, ["GET x"]) == ["-1"]

    # Rule: single capacity eviction
    assert run_commands(
        1, ["PUT a 1", "PUT b 2", "GET a", "GET b"]
    ) == ["-1", "2"]

    # Rule: PUT prints nothing (outputs only from GET)
    assert run_commands(2, ["PUT a 1", "PUT b 2"]) == []

    # Rule: GET hit refreshes recency even if repeated
    # cap 2: put a, put b, get b, get a, put c -> evicts b
    assert run_commands(
        2,
        ["PUT a 1", "PUT b 2", "GET b", "GET a", "PUT c 3", "GET a", "GET b", "GET c"],
    ) == ["2", "1", "1", "-1", "3"]

    # Rule: large-ish capacity works
    cmds = []
    for i in range(100):
        cmds.append(f"PUT k{i} v{i}")
    for i in range(100):
        cmds.append(f"GET k{i}")
    out = run_commands(100, cmds)
    assert out == [f"v{i}" for i in range(100)]

    # Rule: overwrite does not change count (no spurious eviction)
    # cap 2: put a, put b, put a, put a, put a -> still a,b present
    assert run_commands(
        2, ["PUT a 1", "PUT b 2", "PUT a 3", "PUT a 4", "GET a", "GET b"]
    ) == ["4", "2"]

    # Rule: LRU order after overwrite of non-LRU key
    # cap 2: put a, put b, put a 5, put c 6 -> evicts b
    assert run_commands(
        2, ["PUT a 1", "PUT b 2", "PUT a 5", "PUT c 6", "GET a", "GET b", "GET c"]
    ) == ["5", "-1", "6"]


def main():
    data = sys.stdin.read().split()
    if not data:
        return
    idx = 0
    capacity = int(data[idx])
    idx += 1
    cache = LRUCache(capacity)
    out = []
    while idx < len(data):
        op = data[idx]
        idx += 1
        if op == "GET":
            key = data[idx]
            idx += 1
            out.append(str(cache.get(key)))
        elif op == "PUT":
            key = data[idx]
            value = data[idx + 1]
            idx += 2
            cache.put(key, value)
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
