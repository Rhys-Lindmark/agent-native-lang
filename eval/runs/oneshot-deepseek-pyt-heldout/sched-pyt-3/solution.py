import sys
import heapq


class Scheduler:
    def __init__(self):
        self.heap = []          # (-priority, seq, name)
        self.entries = {}       # name -> [priority, seq, active]
        self.seq = 0

    def add(self, name, p):
        if name in self.entries:
            return "ERR"
        self.seq += 1
        entry = [p, self.seq, True]
        self.entries[name] = entry
        heapq.heappush(self.heap, (-p, self.seq, name))
        return "OK"

    def _clean(self):
        while self.heap:
            negp, seq, name = self.heap[0]
            entry = self.entries.get(name)
            if entry is None or not entry[2] or entry[1] != seq or -entry[0] != negp:
                heapq.heappop(self.heap)
            else:
                return name
        return None

    def run(self):
        name = self._clean()
        if name is None:
            return "IDLE"
        heapq.heappop(self.heap)
        self.entries[name][2] = False
        del self.entries[name]
        return name

    def peek(self):
        name = self._clean()
        return "IDLE" if name is None else name

    def boost(self, name, d):
        if name not in self.entries:
            return "ERR"
        entry = self.entries[name]
        entry[2] = False  # invalidate old heap entry
        entry[0] += d
        self.seq += 1
        entry[1] = self.seq
        entry[2] = True
        heapq.heappush(self.heap, (-entry[0], entry[1], name))
        return "OK"

    def count(self):
        return str(len(self.entries))


def process(lines):
    s = Scheduler()
    out = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        parts = line.split(" ")
        cmd = parts[0]
        if cmd == "ADD":
            out.append(s.add(parts[1], int(parts[2])))
        elif cmd == "RUN":
            out.append(s.run())
        elif cmd == "PEEK":
            out.append(s.peek())
        elif cmd == "BOOST":
            out.append(s.boost(parts[1], int(parts[2])))
        elif cmd == "COUNT":
            out.append(s.count())
    return out


def selftest():
    # Basic add/run/peek/count
    s = Scheduler()
    assert s.add("a", 5) == "OK"
    assert s.add("b", 9) == "OK"
    assert s.add("c", 9) == "OK"
    assert s.peek() == "b"
    assert s.count() == "3"
    assert s.add("a", 1) == "ERR"
    assert s.boost("b", 0) == "OK"
    assert s.run() == "c"  # b boosted later, so c eligible earlier among ties
    assert s.run() == "b"
    assert s.count() == "1"
    assert s.boost("zz", 1) == "ERR"
    assert s.run() == "a"
    assert s.run() == "IDLE"
    assert s.peek() == "IDLE"
    assert s.count() == "0"

    # Re-add after RUN
    s = Scheduler()
    assert s.add("x", 3) == "OK"
    assert s.run() == "x"
    assert s.add("x", 1) == "OK"
    assert s.peek() == "x"

    # Priority ties by insertion order
    s = Scheduler()
    s.add("p", 5)
    s.add("q", 5)
    s.add("r", 5)
    assert s.run() == "p"
    assert s.run() == "q"
    assert s.run() == "r"

    # BOOST changes tie order
    s = Scheduler()
    s.add("a", 5)
    s.add("b", 5)
    assert s.boost("a", 0) == "OK"
    assert s.run() == "b"
    assert s.run() == "a"

    # BOOST to exceed 32-bit
    s = Scheduler()
    s.add("big", 0)
    for _ in range(3):
        assert s.boost("big", 2_000_000_000) == "OK"
    s.add("other", 1_000_000_000)
    assert s.peek() == "big"

    # BOOST negative
    s = Scheduler()
    s.add("a", 10)
    s.add("b", 5)
    assert s.boost("a", -10) == "OK"
    assert s.peek() == "b"

    # BOOST nonexistent
    s = Scheduler()
    assert s.boost("nope", 1) == "ERR"

    # Empty run/peek
    s = Scheduler()
    assert s.run() == "IDLE"
    assert s.peek() == "IDLE"
    assert s.count() == "0"

    # Example flow
    lines = [
        "ADD a 5", "ADD b 9", "ADD c 9", "PEEK", "BOOST b 0",
        "RUN", "RUN", "COUNT", "BOOST zz 1",
    ]
    assert process(lines) == [
        "OK", "OK", "OK", "b", "OK", "c", "b", "1", "ERR",
    ]


if __name__ == "__main__":
    data = sys.stdin.read().splitlines()
    result = process(data)
    sys.stdout.write("\n".join(result))
    if result:
        sys.stdout.write("\n")
