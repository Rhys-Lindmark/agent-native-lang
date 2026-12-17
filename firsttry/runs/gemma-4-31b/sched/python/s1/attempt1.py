import sys
import heapq

def solve():
    # We need to track tasks by name for O(1) or O(log N) access.
    # We need a priority queue for RUN and PEEK.
    # To handle the "earliest eligible" tie-breaker and the BOOST update:
    # 1. Use a counter (sequence number) to track when a task becomes eligible.
    # 2. Use a dictionary to store the current priority and sequence number of each task.
    # 3. Use a max-heap. Since Python's heapq is a min-heap, we store priority as -p.
    # 4. Implement "lazy deletion": when a task's priority is boosted or it's run,
    #    the old entry remains in the heap but is marked as invalid.

    name_to_data = {} # name -> [priority, sequence_number]
    heap = [] # elements: (-priority, sequence_number, name)
    seq_counter = 0
    
    # Read from stdin line by line
    input_data = sys.stdin.read().splitlines()
    
    for line in input_data:
        line = line.strip()
        if not line:
            continue
        
        parts = line.split(' ')
        cmd = parts[0]
        
        if cmd == 'ADD':
            name = parts[1]
            p = int(parts[2])
            if name in name_to_data:
                print("ERR")
            else:
                # Sequence number ensures FIFO for equal priorities
                name_to_data[name] = [p, seq_counter]
                heapq.heappush(heap, (-p, seq_counter, name))
                seq_counter += 1
                print("OK")
                
        elif cmd == 'RUN':
            # Clean heap of stale entries (those whose priority or seq doesn't match current)
            while heap:
                neg_p, seq, name = heap[0]
                if name in name_to_data and name_to_data[name][0] == -neg_p and name_to_data[name][1] == seq:
                    break
                heapq.heappop(heap)
            
            if not heap:
                print("IDLE")
            else:
                neg_p, seq, name = heapq.heappop(heap)
                print(name)
                del name_to_data[name]
                
        elif cmd == 'PEEK':
            while heap:
                neg_p, seq, name = heap[0]
                if name in name_to_data and name_to_data[name][0] == -neg_p and name_to_data[name][1] == seq:
                    break
                heapq.heappop(heap)
                
            if not heap:
                print("IDLE")
            else:
                print(heap[0][2])
                
        elif cmd == 'BOOST':
            name = parts[1]
            d = int(parts[2])
            if name not in name_to_data:
                print("ERR")
            else:
                # Update priority and update sequence number to "now"
                name_to_data[name][0] += d
                name_to_data[name][1] = seq_counter
                new_p = name_to_data[name][0]
                heapq.heappush(heap, (-new_p, seq_counter, name))
                seq_counter += 1
                print("OK")
                
        elif cmd == 'COUNT':
            print(len(name_to_data))

if __name__ == "__main__":
    solve()

