import sys
from heapq import heappush, heappop


def selftest():
    # Rule: ADD prints OK, duplicate waiting name prints ERR.
    s = Scheduler()
    assert s.add("a", 5) == "OK"
    assert s.add("a", 6) == "ERR"

    # Rule: RUN removes highest priority, ties by earliest eligibility.
    s = Scheduler()
    s.add("a", 5)
    s.add("b", 9)
    s.add("c", 9)
    assert s.peek() == "b"
    assert s.run() == "b"
    assert s.run() == "c"
    assert s.run() == "a"
    assert s.run() == "IDLE"

    # Rule: PEEK does not remove.
    s = Scheduler()
    s.add("x", 1)
    assert s.peek() == "x"
    assert s.count() == 1
    assert s.peek() == "x"

    # Rule: BOOST adds d, makes eligible now (after all currently waiting for ties).
    s = Scheduler()
    s.add("a", 5)
    s.add("b", 9)
    s.add("c", 9)
    assert s.boost("b", 0) == "OK"
    assert s.run() == "c"
    assert s.run() == "b"

    # Rule: BOOST on missing name prints ERR.
    s = Scheduler()
    assert s.boost("zz", 1) == "ERR"

    # Rule: priorities can exceed 32-bit range.
    s = Scheduler()
    s.add("big", 10**9)
    for _ in range(3):
        s.boost("big", 2 * 10**9)
    assert s.peek() == "big"

    # Rule: a name that has been RUN may be ADDed again.
    s = Scheduler()
    s.add("n", 1)
    assert s.run() == "n"
    assert s.add("n", 2) == "OK"
    assert s.run() == "n"

    # Rule: COUNT counts waiting tasks.
    s = Scheduler()
    assert s.count() == 0
    s.add("a", 1)
    s.add("b", 2)
    assert s.count() == 2
    s.run()
    assert s.count() == 1

    # Rule: BOOST with negative d.
    s = Scheduler()
    s.add("a", 10)
    s.add("b", 5)
    s.boost("a", -10)
    assert s.run() == "b"
    assert s.run() == "a"

    # Rule: empty lines skipped; well-formed tokens.
    # (parsing is exercised via main, but test command dispatch logic)
    s = Scheduler()
    assert dispatch(s, "ADD a 5") == "OK"
    assert dispatch(s, "COUNT") == "1"
    assert dispatch(s, "RUN") == "a"
    assert dispatch(s, "PEEK") == "IDLE"


class Scheduler:
    def __init__(self):
        self.heap = []          # (-priority, eligibility_counter, name)
        self.waiting = {}       # name -> (priority, counter)
        self.counter = 0        # increments on every ADD / BOOST

    def add(self, name, p):
        if name in self.waiting:
            return "ERR"
        c = self.counter
        self.counter += 1
        self.waiting[name] = (p, c)
        heappush(self.heap, (-p, c, name))
        return "OK"

    def run(self):
        if not self.waiting:
            return "IDLE"
        name = self._pop_valid()
        del self.waiting[name]
        return name

    def peek(self):
        if not self.waiting:
            return "IDLE"
        negp, c, name = self.heap[0]
        return name

    def boost(self, name, d):
        if name not in self.waiting:
            return "ERR"
        oldp, _ = self.waiting[name]
        newp = oldp + d
        c = self.counter
        self.counter += 1
        self.waiting[name] = (newp, c)
        heappush(self.heap, (-newp, c, name))
        return "OK"

    def count(self):
        return len(self.waiting)

    def _pop_valid(self):
        while True:
            negp, c, name = heappop(self.heap)
            entry = self.waiting.get(name)
            if entry is not None and entry == (-negp, c):
                return name
            # stale entry, skip


def dispatch(sched, line):
    parts = line.split(" ")
    cmd = parts[0]
    if cmd == "ADD":
        return sched.add(parts[1], int(parts[2]))
    if cmd == "RUN":
        return sched.run()
    if cmd == "PEEK":
        return sched.peek()
    if cmd == "BOOST":
        return sched.boost(parts[1], int(parts[2]))
    if cmd == "COUNT":
        return str(sched.count())
    raise ValueError("unknown command: " + cmd)


def main():
    sched = Scheduler()
    out = []
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        out.append(dispatch(sched, line))
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
