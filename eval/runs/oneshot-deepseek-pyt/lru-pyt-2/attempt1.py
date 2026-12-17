import sys


class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.data = {}          # key -> value
        self.order = {}         # key -> node
        self.head = None        # most recently used
        self.tail = None        # least recently used

    def _remove(self, key):
        node = self.order[key]
        prev_node = node[0]
        next_node = node[1]
        if prev_node is not None:
            self.order[prev_node][1] = next_node
        else:
            self.head = next_node
        if next_node is not None:
            self.order[next_node][0] = prev_node
        else:
            self.tail = prev_node
        del self.order[key]

    def _add_front(self, key):
        # insert as most recently used
        self.order[key] = [None, self.head]
        if self.head is not None:
            self.order[self.head][0] = key
        self.head = key
        if self.tail is None:
            self.tail = key

    def _touch(self, key):
        if self.head == key:
            return
        self._remove(key)
        self._add_front(key)

    def get(self, key):
        if key not in self.data:
            return -1
        self._touch(key)
        return self.data[key]

    def put(self, key, value):
        if self.capacity == 0:
            return
        if key in self.data:
            self.data[key] = value
            self._touch(key)
            return
        self.data[key] = value
        self._add_front(key)
        if len(self.data) > self.capacity:
            lru = self.tail
            del self.data[lru]
            self._remove(lru)


def selftest():
    # Basic example from the task
    c = LRUCache(2)
    c.put("a", "1")
    c.put("b", "2")
    assert c.get("a") == "1"
    c.put("c", "3")
    assert c.get("b") == "-1"
    assert c.get("c") == "3"

    # Capacity 0: nothing stored
    z = LRUCache(0)
    z.put("x", "9")
    assert z.get("x") == "-1"

    # GET miss returns -1
    m = LRUCache(3)
    assert m.get("nope") == "-1"

    # PUT overwrite updates value
    o = LRUCache(2)
    o.put("k", "v1")
    o.put("k", "v2")
    assert o.get("k") == "v2"

    # Overwrite refreshes recency
    r = LRUCache(2)
    r.put("a", "1")
    r.put("b", "2")
    r.put("a", "10")   # a becomes MRU
    r.put("c", "3")    # should evict b
    assert r.get("a") == "10"
    assert r.get("b") == "-1"
    assert r.get("c") == "3"

    # GET hit refreshes recency
    g = LRUCache(2)
    g.put("a", "1")
    g.put("b", "2")
    assert g.get("a") == "1"  # a becomes MRU
    g.put("c", "3")           # evict b
    assert g.get("b") == "-1"
    assert g.get("a") == "1"
    assert g.get("c") == "3"

    # Eviction order: LRU is evicted
    e = LRUCache(3)
    e.put("a", "1")
    e.put("b", "2")
    e.put("c", "3")
    e.put("d", "4")  # evict a
    assert e.get("a") == "-1"
    assert e.get("b") == "2"
    assert e.get("c") == "3"
    assert e.get("d") == "4"

    # After eviction, remaining order preserved
    p = LRUCache(2)
    p.put("a", "1")
    p.put("b", "2")
    p.put("c", "3")  # evict a
    p.put("d", "4")  # evict b
    assert p.get("a") == "-1"
    assert p.get("b") == "-1"
    assert p.get("c") == "3"
    assert p.get("d") == "4"

    # Capacity 1
    one = LRUCache(1)
    one.put("a", "1")
    assert one.get("a") == "1"
    one.put("b", "2")
    assert one.get("a") == "-1"
    assert one.get("b") == "2"

    # Repeated GET on one key then insert
    rep = LRUCache(2)
    rep.put("a", "1")
    rep.put("b", "2")
    assert rep.get("a") == "1"
    assert rep.get("a") == "1"
    rep.put("c", "3")
    assert rep.get("b") == "-1"

    # PUT same key at capacity doesn't evict
    same = LRUCache(2)
    same.put("a", "1")
    same.put("b", "2")
    same.put("a", "3")
    assert same.get("a") == "3"
    assert same.get("b") == "2"


def main():
    data = sys.stdin.read().split()
    if not data:
        return
    idx = 0
    capacity = int(data[idx]); idx += 1
    cache = LRUCache(capacity)
    out = []
    n = len(data)
    while idx < n:
        op = data[idx]; idx += 1
        if op == "GET":
            key = data[idx]; idx += 1
            out.append(str(cache.get(key)))
        elif op == "PUT":
            key = data[idx]; idx += 1
            val = data[idx]; idx += 1
            cache.put(key, val)
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    selftest()
    main()
