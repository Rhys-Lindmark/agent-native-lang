import sys
import heapq

class PriorityScheduler:
    def __init__(self):
        self.heap = []
        self.entry_map = {}  # name -> [priority, entry_count]
        self.entry_counter = 0  # to break ties by insertion order

    def add(self, name, priority):
        if name in self.entry_map:
            return "ERR"
        entry = [-priority, self.entry_counter, name]
        self.entry_map[name] = [-priority, self.entry_counter]
        heapq.heappush(self.heap, entry)
        self.entry_counter += 1
        return "OK"

    def run(self):
        if not self.heap:
            return "IDLE"
        # Pop the highest priority (lowest negative value)
        neg_priority, entry_count, name = heapq.heappop(self.heap)
        del self.entry_map[name]
        return name

    def peek(self):
        if not self.heap:
            return "IDLE"
        # The heap is a min-heap on (neg_priority, entry_count, name)
        neg_priority, entry_count, name = self.heap[0]
        return name

    def boost(self, name, delta):
        if name not in self.entry_map:
            return "ERR"
        # Update the priority and entry_counter for this name
        old_neg_priority, entry_count = self.entry_map[name]
        new_neg_priority = old_neg_priority - delta
        self.entry_map[name] = [new_neg_priority, self.entry_counter]
        # Push the updated entry into the heap
        heapq.heappush(self.heap, [new_neg_priority, self.entry_counter, name])
        self.entry_counter += 1
        return "OK"

    def count(self):
        return len(self.heap)

def main():
    scheduler = PriorityScheduler()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        cmd = parts[0]
        if cmd == "ADD":
            name = parts[1]
            p = int(parts[2])
            print(scheduler.add(name, p))
        elif cmd == "RUN":
            print(scheduler.run())
        elif cmd == "PEEK":
            print(scheduler.peek())
        elif cmd == "BOOST":
            name = parts[1]
            d = int(parts[2])
            print(scheduler.boost(name, d))
        elif cmd == "COUNT":
            print(scheduler.count())

if __name__ == "__main__":
    main()
