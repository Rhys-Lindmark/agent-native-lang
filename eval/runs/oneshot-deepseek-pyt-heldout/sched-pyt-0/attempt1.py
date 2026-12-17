import sys
import heapq


class Scheduler:
    def __init__(self):
        self.heap = []          # entries: (-priority, seq, name)
        self.waiting = {}       # name -> current priority
        self.seq = 0            # increasing sequence number for tie-breaking
        self.counter = 0        # number of waiting tasks

    def add(self, name, priority):
        if name in self.waiting:
            return "ERR"
        self.waiting[name] = priority
        self.seq += 1
        heapq.heappush(self.heap, (-priority, self.seq, name))
        self.counter += 1
        return "OK"

    def _clean(self):
        # Remove stale heap entries (tasks no longer waiting, or outdated priority)
        while self.heap:
            negp, s, name = self.heap[0]
            if name in self.waiting and self.waiting[name] == -negp and self._seq_for(name) == s:
                break
            heapq.heappop(self.heap)

    def _seq_for(self, name):
        return self.seq_of[name]

    def run(self):
        self._clean()
        if not self.heap:
            return "IDLE"
        negp, s, name = heapq.heappop(self.heap)
        del self.waiting[name]
        del self.seq_of[name]
        self.counter -= 1
        return name

    def peek(self):
        self._clean()
        if not self.heap:
            return "IDLE"
        return self.heap[0][2]

    def boost(self, name, d):
        if name not in self.waiting:
            return "ERR"
        self.waiting[name] += d
        self.seq += 1
        heapq.heappush(self.heap, (-self.waiting[name], self.seq, name))
        self.seq_of[name] = self.seq
        return "OK"

    def count(self):
        return str(self.counter)


def selftest():
    s = Scheduler()
    assert s.run() == "IDLE"
    assert s.peek() == "IDLE"
    assert s.count() == "0"
    assert s.add("a", 5) == "OK"
    assert s.add("a", 5) == "ERR"
    assert s.add("b", 9) == "OK"
    assert s.add("c", 9) == "OK"
    assert s.peek() == "b"
    assert s.boost("b", 0) == "OK"
    assert s.run() == "c"
    assert s.run() == "b"
    assert s.count() == "1"
    assert s.boost("zz", 1) == "ERR"
    assert s.run() == "a"
    assert s.run() == "IDLE"

    s = Scheduler()
    s.add("x", 1)
    s.add("y", 1)
    assert s.run() == "x"
    assert s.run() == "y"

    s = Scheduler()
    s.add("x", 1)
    s.add("y", 1)
    s.boost("x", 0)
    assert s.run() == "y"
    assert s.run() == "x"

    s = Scheduler()
    s.add("x", 10)
    s.add("y", 5)
    s.boost("y", 10)
    assert s.run() == "y"
    s.add("y", 100)
    assert s.run() == "y"
    assert s.run() == "x"

    s = Scheduler()
    s.add("a", 1)
    s.boost("a", 2)
    s.boost("a", 3)
    assert s.peek() == "a"
    assert s.run() == "a"

    s = Scheduler()
    s.add("a", 1)
    s.add("b", 2)
    s.boost("a", 5)
    assert s.run() == "a"
    assert s.run() == "b"

    s = Scheduler()
    s.add("a", 1)
    s.run()
    assert s.add("a", 2) == "OK"
    assert s.run() == "a"

    s = Scheduler()
    s.add("a", 10**9)
    s.boost("a", 2 * 10**9)
    assert s.peek() == "a"
    assert s.run() == "a"

    s = Scheduler()
    s.add("a", -10**9)
    s.add("b", -10**9 + 1)
    assert s.run() == "b"
    assert s.run() == "a"


def main():
    s = Scheduler()
    out = []
    for line in sys.stdin:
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
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
