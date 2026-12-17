import sys
import heapq

class PriorityScheduler:
    def __init__(self):
        self.heap = []
        self.entry_map = {}  # name -> [priority, entry_count, is_valid]
        self.entry_counter = 0  # to break ties by insertion order

    def add(self, name, priority):
        if name in self.entry_map:
            return "ERR"
        entry = [-priority, self.entry_counter, name]
        self.entry_map[name] = [entry[0], entry[1], True]
        heapq.heappush(self.heap, entry)
        self.entry_counter += 1
        return "OK"

    def run(self):
        while self.heap:
            neg_priority, entry_count, name = heapq.heappop(self.heap)
            if self.entry_map.get(name, [None, None, False])[2]:  # Check if valid
                del self.entry_map[name]
                return name
        return "IDLE"

    def peek(self):
        if not self.heap:
            return "IDLE"
        # Find the first valid entry
        for neg_priority, entry_count, name in self.heap:
            if self.entry_map.get(name, [None, None, False])[2]:
                return name
        return "IDLE"

    def boost(self, name, delta):
        if name not in self.entry_map:
            return "ERR"
        entry = self.entry_map[name]
        if not entry[2]:  # Check if valid
            return "ERR"
        # Invalidate the old entry
        entry[2] = False
        # Add new entry with increased priority
        new_neg_priority = entry[0] - delta
        new_entry = [new_neg_priority, self.entry_counter, name]
        self.entry_map[name] = [new_neg_priority, self.entry_counter, True]
        heapq.heappush(self.heap, new_entry)
        self.entry_counter += 1
        return "OK"

    def count(self):
        return sum(1 for entry in self.entry_map.values() if entry[2])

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
