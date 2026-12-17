import sys
import heapq

def solve():
    # To handle priority and arrival order (FIFO for ties):
    # We use a max-heap. Python's heapq is a min-heap.
    # We store tuples: (-priority, sequence_number, name)
    # The sequence_number ensures that among equal priorities, 
    # the one that entered/was updated earliest is picked.
    
    pq = []
    # Maps name -> [priority, sequence_number, is_valid]
    # is_valid is a boolean used for lazy deletion (since we can't 
    # easily remove/update elements in a heapq).
    tasks = {}
    
    # Global counter to track arrival/update order
    counter = 0
    
    # Read from stdin
    lines = sys.stdin.read().splitlines()
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        parts = line.split()
        cmd = parts[0]
        
        if cmd == 'ADD':
            name = parts[1]
            priority = int(parts[2])
            if name in tasks and tasks[name][2]:
                print("ERR")
            else:
                # Initialize task entry: [priority, sequence, active_flag]
                tasks[name] = [priority, counter, True]
                heapq.heappush(pq, (-priority, counter, name))
                counter += 1
                print("OK")
                
        elif cmd == 'RUN':
            # Clean the heap top of invalid (boosted or already run) entries
            while pq and (pq[0][2] not in tasks or not tasks[pq[0][2]][2] or tasks[pq[0][2]][1] != pq[0][1]):
                heapq.heappop(pq)
                
            if not pq:
                print("IDLE")
            else:
                neg_p, seq, name = heapq.heappop(pq)
                tasks[name][2] = False # Mark as no longer waiting
                print(name)
                
        elif cmd == 'PEEK':
            while pq and (pq[0][2] not in tasks or not tasks[pq[0][2]][2] or tasks[pq[0][2]][1] != pq[0][1]):
                heapq.heappop(pq)
                
            if not pq:
                print("IDLE")
            else:
                print(pq[0][2])
                
        elif cmd == 'BOOST':
            name = parts[1]
            delta = int(parts[2])
            if name not in tasks or not tasks[name][2]:
                print("ERR")
            else:
                # Update priority and set new sequence number to make it "newest"
                tasks[name][0] += delta
                tasks[name][1] = counter
                counter += 1
                # Push the updated priority and new sequence into the heap
                heapq.heappush(pq, (-tasks[name][0], tasks[name][1], name))
                print("OK")
                
        elif cmd == 'COUNT':
            # The number of waiting tasks is the count of entries in tasks dict marked True
            count = sum(1 for t in tasks.values() if t[2])
            print(count)

if __name__ == "__main__":
    solve()
