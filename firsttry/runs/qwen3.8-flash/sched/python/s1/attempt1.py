import sys

def main():
    # We need to track:
    # - name -> (priority, eligibility_order) for waiting tasks
    # - a way to find the task with highest priority, and among ties, earliest eligibility order
    # - an incrementing counter for eligibility order (when added or boosted)
    
    # For efficiency, we can use a heap. But since priorities can change via BOOST,
    # we need lazy deletion or re-insertion.
    
    # Let's maintain:
    # - active_tasks: dict mapping name -> [priority, eligibility_order, is_valid]
    #   Actually, we'll use a version/validity flag approach.
    # - A max-heap using negative priority for Python's min-heap.
    #   Each heap entry: (-priority, eligibility_order, name, validity_id)
    # - We also need to know the current validity of each task.
    
    # Simpler approach: use a list-based structure but with up to 20000 commands,
    # even O(n) per RUN might be acceptable (20000 * 20000 = 400M worst case, which may be too slow).
    # Better to use a heap with lazy deletion.
    
    import heapq
    
    # active: dict name -> (priority, eligibility_order)
    # We'll assign a global increasing eligibility counter.
    # When a task is ADDed or BOOSTed, it gets a new eligibility order.
    
    # For lazy deletion in heap:
    # Each heap item: (-priority, eligibility_order, name, seq)
    # where seq is a unique sequence number for this heap insertion.
    # We maintain active[name] = (priority, eligibility_order, seq)
    # When we pop from heap, we check if the item matches active[name]. If not, skip.
    
    active = {}  # name -> (priority, eligibility_order, seq)
    heap = []    # entries: (-priority, eligibility_order, name, seq)
    elig_counter = 0
    seq_counter = 0
    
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
            
            if name in active:
                output_lines.append("ERR")
            else:
                elig_counter += 1
                seq_counter += 1
                active[name] = (p, elig_counter, seq_counter)
                heapq.heappush(heap, (-p, elig_counter, name, seq_counter))
                output_lines.append("OK")
        
        elif cmd == 'RUN':
            # Find the top valid task
            while heap:
                neg_p, eorder, name, sq = heap[0]
                # Check if this entry is still valid
                if name in active and active[name][0] == -neg_p and active[name][1] == eorder and active[name][2] == sq:
                    break
                else:
                    heapq.heappop(heap)
            else:
                # Heap was empty after cleaning
                output_lines.append("IDLE")
                continue
            
            # Pop the valid one
            neg_p, eorder, name, sq = heapq.heappop(heap)
            del active[name]
            output_lines.append(name)
        
        elif cmd == 'PEEK':
            while heap:
                neg_p, eorder, name, sq = heap[0]
                if name in active and active[name][0] == -neg_p and active[name][1] == eorder and active[name][2] == sq:
                    output_lines.append(name)
                    break
                else:
                    heapq.heappop(heap)
            else:
                output_lines.append("IDLE")
        
        elif cmd == 'BOOST':
            name = parts[1]
            d = int(parts[2])
            
            if name not in active:
                output_lines.append("ERR")
            else:
                old_p, old_eorder, old_sq = active[name]
                new_p = old_p + d
                elig_counter += 1
                seq_counter += 1
                new_eorder = elig_counter
                new_sq = seq_counter
                
                active[name] = (new_p, new_eorder, new_sq)
                heapq.heappush(heap, (-new_p, new_eorder, name, new_sq))
                output_lines.append("OK")
        
        elif cmd == 'COUNT':
            output_lines.append(str(len(active)))
    
    print('\n'.join(output_lines))

if __name__ == '__main__':
    main()
