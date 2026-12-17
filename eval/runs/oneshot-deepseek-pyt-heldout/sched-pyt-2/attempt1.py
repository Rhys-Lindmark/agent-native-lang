import sys


def selftest():
    # We test the logic directly using an internal scheduler instance.
    def make():
        return Scheduler()

    # Rule: ADD prints OK, or ERR if a task with that name is already waiting.
    s = make()
    assert s.add("a", 5) == "OK"
    assert s.add("a", 7) == "ERR"  # duplicate name while waiting

    # Rule: RUN removes highest priority; equal priorities -> earliest eligible.
    s = make()
    s.add("a", 5)
    s.add("b", 9)
    s.add("c", 9)
    # b and c tie at 9; b became eligible earlier, so b wins.
    assert s.run() == "b"
    assert s.run() == "c"
    assert s.run() == "a"
    assert s.run() == "IDLE"

    # Rule: PEEK prints what RUN would remove, without removing.
    s = make()
    s.add("x", 1)
    s.add("y", 3)
    assert s.peek() == "y"
    assert s.peek() == "y"  # still there
    assert s.run() == "y"
    assert s.peek() == "x"

    # Rule: BOOST adds d to a waiting task's priority; counts as eligible now.
    s = make()
    s.add("a", 5)
    s.add("b", 3)
    assert s.boost("a", 0) == "OK"   # a now eligible after b for ties? a=5 still > b
    assert s.boost("zz", 1) == "ERR"
    # After BOOST, task counts as eligible now (after everyone already waiting).
    s = make()
    s.add("a", 5)
    s.add("b", 5)   # b eligible after a
    assert s.boost("b", 0) == "OK"  # b re-eligible now, after a
    assert s.run() == "a"
    assert s.run() == "b"
    # BOOST can push priority beyond 32-bit.
    s = make()
    s.add("big", 0)
    s.boost("big", 2 * 10**9)
    s.boost("big", 2 * 10**9)
    assert s.peek() == "big"
    assert s.run() == "big"

    # Rule: COUNT prints number of waiting tasks.
    s = make()
    assert s.count() == 0
    s.add("a", 1)
    s.add("b", 2)
    assert s.count() == 2
    s.run()
    assert s.count() == 1

    # Rule: a name that has been RUN may be ADDed again.
    s = make()
    s.add("a", 1)
    assert s.run() == "a"
    assert s.add("a", 2) == "OK"
    assert s.run() == "a"

    # Rule: negative priorities and IDLE behavior.
    s = make()
    s.add("neg", -5)
    s.add("pos", 3)
    assert s.run() == "pos"
    assert s.run() == "neg"
    assert s.run() == "IDLE"


class Scheduler:
    def __init__(self):
        # name -> [priority, eligible_order]
        self.waiting = {}
        self.order_counter = 0
        # max-heap of (-priority, eligible_order, name)
        self.heap = []

    def _push(self, name, priority, order):
        import heapq
        heapq.heappush(self.heap, (-priority, order, name))

    def _pop_valid(self):
        import heapq
        while self.heap:
            negp, order, name = heapq.heappop(self.heap)
            entry = self.waiting.get(name)
            if entry is not None and entry[1] == order:
                # valid top
                del self.waiting[name]
                return name
        return None

    def add(self, name, priority):
        if name in self.waiting:
            return "ERR"
        self.order_counter += 1
        self.waiting[name] = [priority, self.order_counter]
        self._push(name, priority, self.order_counter)
        return "OK"

    def run(self):
        name = self._pop_valid()
        return name if name is not None else "IDLE"

    def peek(self):
        import heapq
        # find valid top without removing
        while self.heap:
            negp, order, name = self.heap[0]
            entry = self.waiting.get(name)
            if entry is not None and entry[1] == order:
                return name
            heapq.heappop(self.heap)
        return "IDLE"

    def boost(self, name, d):
        if name not in self.waiting:
            return "ERR"
        entry = self.waiting[name]
        entry[0] += d
        # Re-eligible now: new order counter.
        self.order_counter += 1
        entry[1] = self.order_counter
        self._push(name, entry[0], entry[1])
        return "OK"

    def count(self):
        return len(self.waiting)


def main():
    sched = Scheduler()
    out = []
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        parts = line.split(" ")
        cmd = parts[0]
        if cmd == "ADD":
            out.append(sched.add(parts[1], int(parts[2])))
        elif cmd == "RUN":
            out.append(sched.run())
        elif cmd == "PEEK":
            out.append(sched.peek())
        elif cmd == "BOOST":
            out.append(sched.boost(parts[1], int(parts[2])))
        elif cmd == "COUNT":
            out.append(str(sched.count()))
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))


if __name__ == "__main__":
    selftest()
    main()
