import sys
from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity):
        self.capacity = max(0, capacity)
        self.data = OrderedDict()

    def get(self, key):
        if key not in self.data:
            return -1
        value = self.data.pop(key)
        self.data[key] = value
        return value

    def put(self, key, value):
        if self.capacity == 0:
            return
        if key in self.data:
            self.data.pop(key)
        self.data[key] = value
        if len(self.data) > self.capacity:
            self.data.popitem(last=False)


def selftest():
    # Basic example from the task
    c = LRUCache(2)
    c.put('a', '1')
    c.put('b', '2')
    assert c.get('a') == '1'
    c.put('c', '3')
    assert c.get('b') == '-1'
    assert c.get('c') == '3'

    # Capacity 0: nothing is stored, GET always -1
    c0 = LRUCache(0)
    c0.put('x', '1')
    assert c0.get('x') == '-1'
    assert len(c0.data) == 0

    # GET on missing key returns -1
    c = LRUCache(1)
    assert c.get('missing') == '-1'

    # Overwrite existing key updates value and recency
    c = LRUCache(2)
    c.put('a', '1')
    c.put('b', '2')
    c.put('a', '10')  # a becomes most recently used
    c.put('c', '3')   # evicts b (least recently used)
    assert c.get('a') == '10'
    assert c.get('b') == '-1'
    assert c.get('c') == '3'

    # GET hit updates recency
    c = LRUCache(2)
    c.put('a', '1')
    c.put('b', '2')
    assert c.get('a') == '1'  # a now most recently used
    c.put('c', '3')           # evicts b
    assert c.get('b') == '-1'
    assert c.get('a') == '1'
    assert c.get('c') == '3'

    # Eviction order with multiple keys
    c = LRUCache(3)
    c.put('a', '1')
    c.put('b', '2')
    c.put('c', '3')
    c.put('d', '4')  # evicts a
    assert c.get('a') == '-1'
    assert c.get('b') == '2'
    assert c.get('c') == '3'
    assert c.get('d') == '4'

    # Overwriting does not increase size beyond capacity
    c = LRUCache(1)
    c.put('k', 'v1')
    c.put('k', 'v2')
    assert c.get('k') == 'v2'
    assert len(c.data) == 1

    # GET on empty cache
    c = LRUCache(5)
    assert c.get('anything') == '-1'

    # Large-ish capacity sanity
    c = LRUCache(100000)
    for i in range(1000):
        c.put(str(i), str(i * 2))
    assert c.get('0') == '0'
    assert c.get('999') == '1998'


def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    idx = 0
    capacity = int(data[idx]); idx += 1
    cache = LRUCache(capacity)
    out = []
    n = len(data)
    while idx < n:
        op = data[idx]; idx += 1
        if op == b'GET':
            key = data[idx].decode(); idx += 1
            out.append(str(cache.get(key)))
        elif op == b'PUT':
            key = data[idx].decode(); idx += 1
            value = data[idx].decode(); idx += 1
            cache.put(key, value)
        else:
            # Unknown op - ignore token to stay robust
            pass
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')


if __name__ == "__main__":
    main()
