import sys
from heapq import heappush, heappop

def main():
    # We need a priority queue that supports:
    # - ADD name p: add task with priority p
    # - RUN: remove highest priority (max heap), ties broken by earliest eligibility time
    # - PEEK: same as RUN but without removing
    # - BOOST name d: increase priority of existing waiting task, and update its eligibility time to now
    # - COUNT: number of waiting tasks
    
    # Since we need to support BOOST on arbitrary elements, we can't just use a simple heap.
    # One approach: use a lazy deletion strategy with a counter for eligibility order.
    
    # Let's maintain:
    # - A max-heap using negative priorities for Python's min-heap
    # - Each entry in the heap is (-priority, eligibility_time, name)
    # - A dictionary mapping name -> current_priority to check if an entry is stale
    # - A global counter for eligibility time (incremented on each ADD or BOOST)
    
    # When we do ADD or BOOST, we increment the time counter and push a new entry.
    # For BOOST, we also update the current_priority in the dict.
    # When popping from the heap, we check if the popped entry matches the current state.
    
    heap = []  # entries are (-priority, time, name)
    current_priority = {}  # name -> priority
    time_counter = 0
    
    output_lines = []
    
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        
        parts = line.split(' ')
        cmd = parts[0]
        
        if cmd == 'ADD':
            name = parts[1]
            p = int(parts[2])
            
            if name in current_priority:
                output_lines.append("ERR")
            else:
                current_priority[name] = p
                time_counter += 1
                heappush(heap, (-p, time_counter, name))
                output_lines.append("OK")
                
        elif cmd == 'RUN':
            # Pop until we find a valid entry or heap is empty
            while heap:
                neg_p, t, name = heap[0]
                # Check if this entry is still valid
                if name not in current_priority:
                    heappop(heap)
                    continue
                # The priority should match what's stored
                expected_neg_p = -current_priority[name]
                if neg_p != expected_neg_p:
                    heappop(heap)
                    continue
                # This is a valid entry
                heappop(heap)
                del current_priority[name]
                output_lines.append(name)
                break
            else:
                output_lines.append("IDLE")
                
        elif cmd == 'PEEK':
            # Similar to RUN but don't remove
            found = False
            while heap:
                neg_p, t, name = heap[0]
                if name not in current_priority:
                    heappop(heap)
                    continue
                expected_neg_p = -current_priority[name]
                if neg_p != expected_neg_p:
                    heappop(heap)
                    continue
                # Valid entry at top
                output_lines.append(name)
                found = True
                break
            
            if not found:
                output_lines.append("IDLE")
                
        elif cmd == 'BOOST':
            name = parts[1]
            d = int(parts[2])
            
            if name not in current_priority:
                output_lines.append("ERR")
            else:
                new_priority = current_priority[name] + d
                current_priority[name] = new_priority
                time_counter += 1
                heappush(heap, (-new_priority, time_counter, name))
                output_lines.append("OK")
                
        elif cmd == 'COUNT':
            output_lines.append(str(len(current_priority)))
    
    print('\n'.join(output_lines))

if __name__ == '__main__':
    main()
