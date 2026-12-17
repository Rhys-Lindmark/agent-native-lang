import sys
import heapq

class PriorityScheduler:
    def __init__(self):
        self.heap = []  # (priority, seq, name)
        self.entry_map = {}  # name -> [priority, seq]
        self.seq = 0

    def add(self, name, priority):
        if name in self.entry_map:
            return "ERR"
        self.entry_map[name] = [priority, self.seq]
        heapq.heappush(self.heap, (priority, self.seq, name))
        self.seq += 1
        return "OK"

    def run(self):
        if not self.heap:
            return "IDLE"
        while self.heap:
            priority, seq, name = heapq.heappop(self.heap)
            if name in self.entry_map and self.entry_map[name] == [priority, seq]:
                del self.entry_map[name]
                return name
        return "IDLE"

    def peek(self):
        if not self.heap:
            return "IDLE"
        # We need to find the top valid entry
        temp = []
        found = None
        while self.heap:
            priority, seq, name = heapq.heappop(self.heap)
            if name in self.entry_map and self.entry_map[name] == [priority, seq]:
                found = name
                heapq.heappush(self.heap, (priority, seq, name))
                temp.append((priority, seq, name))
                break
            temp.append((priority, seq, name))
        # Put back all entries
        for item in temp:
            heapq.heappush(self.heap, item)
        return found if found is not None else "IDLE"

    def boost(self, name, delta):
        if name not in self.entry_map:
            return "ERR"
        priority, seq = self.entry_map[name]
        # Mark the old entry as invalid by removing from map
        del self.entry_map[name]
        new_priority = priority + delta
        self.entry_map[name] = [new_priority, self.seq]
        heapq.heappush(self.heap, (new_priority, self.seq, name))
        self.seq += 1
        return "OK"

    def count(self):
        return str(len(self.entry_map))

def main():
    import sys
    scheduler = PriorityScheduler()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        cmd = parts[0]
        if cmd == "ADD":
            if len(parts) != 3:
                continue
            name, p_str = parts[1], parts[2]
            try:
                p = int(p_str)
            except ValueError:
                print("ERR")
                continue
            print(scheduler.add(name, p))
        elif cmd == "RUN":
            print(scheduler.run())
        elif cmd == "PEEK":
            print(scheduler.peek())
        elif cmd == "BOOST":
            if len(parts) != 3:
                print("ERR")
                continue
            name, d_str = parts[1], parts[2]
            try:
                d = int(d_str)
            except ValueError:
                print("ERR")
                continue
            print(scheduler.boost(name, d))
        elif cmd == "COUNT":
            print(scheduler.count())
        else:
            print("ERR")

if __name__ == "__main__":
    main()
