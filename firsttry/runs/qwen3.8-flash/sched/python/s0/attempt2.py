import sys
from heapq import heappush, heappop

def main():
    # We need a priority scheduler.
    # Commands: ADD, RUN, PEEK, BOOST, COUNT.
    
    # Key constraints:
    # - Highest priority first.
    # - Ties broken by "earliest eligible time".
    # - BOOST makes the task eligible *now*, i.e., it gets a new timestamp that is later than all existing tasks' timestamps for tie-breaking purposes? 
    #   Wait, let's re-read carefully: "The task then counts as eligible now, i.e. after every task already waiting, for ties."
    #   This means if two tasks have the same priority, the one with the *smaller* eligibility time (added earlier) runs first.
    #   When we BOOST, the eligibility time becomes "now", which is larger than any previous eligibility time. So in a tie, the boosted task goes *after* others with the same priority that were added/boosted earlier.
    
    # Example trace from problem:
    # ADD a 5 -> OK
    # ADD b 9 -> OK, time=1
    # ADD c 9 -> OK, time=2
    # PEEK -> b (priority 9, time 1 vs c priority 9, time 2. b has smaller time, so higher rank)
    # BOOST b 0 -> OK. New priority 9. New time=3. Entry (-9, 3, 'b') pushed. Old entry (-9, 1, 'b') still in heap but stale.
    # RUN -> Should pick highest priority. Candidates: a(-5,?), b_new(-9,3), c(-9,2).
    #   Max priority is 9. Between b(time 3) and c(time 2). Smaller time wins. c has time 2 < 3. So c should run.
    #   The expected output says `c`. My previous code output `b`. Why?
    #   In my previous code, I used lazy deletion. Let's see what happened.
    #   Heap entries pushed:
    #     ADD a: (-5, 1, a)
    #     ADD b: (-9, 2, b)  <-- Note: time counter increments on each ADD/BOOST. Let's say t starts at 0.
    #     ADD c: (-9, 3, c)
    #     PEEK: looks at top. Top is min of heap. Min of [(-5,1,a), (-9,2,b), (-9,3,c)] is (-9,2,b). Correctly identifies b.
    #     BOOST b 0: current_priority[b] = 9+0=9. time_counter becomes 4. Push (-9, 4, b).
    #     Heap now has: [(-5,1,a), (-9,2,b), (-9,3,c), (-9,4,b)]
    #     RUN: Pop top. Top is (-9,2,b). Check validity: name 'b' is in current_priority. Priority matches? Yes (9). Time match? No, we don't check time against stored time, we just check if priority matches. 
    #       BUT, the issue is that there are multiple entries for 'b'. The old one (-9,2,b) is still in the heap. It is considered "valid" because current_priority['b'] == 9. 
    #       However, logically, the "current" state of 'b' corresponds to the most recent boost/addition. The old entry represents an outdated eligibility time.
    #       If we pop the old entry (-9,2,b), we treat it as valid and remove 'b'. But 'b' should have eligibility time 4, not 2. 
    #       Actually, the rule is: among equal priorities, earliest eligibility wins. 
    #       Current valid tasks:
    #         a: p=5, t=1
    #         b: p=9, t=4 (updated by boost)
    #         c: p=9, t=3
    #       Comparing b and c: both p=9. c has t=3, b has t=4. 3 < 4, so c is earlier. c should run.
    #       
    #       My lazy deletion approach failed because I didn't invalidate the old entry for 'b'. When I push a new entry for 'b', the old entry for 'b' remains in the heap. Since the priority hasn't changed (boost 0), the old entry looks identical in terms of priority key. The heap doesn't know it's stale unless I explicitly track versions or ensure only the latest entry is considered valid.
    
    # Fix: Use a version number or generation counter for each task.
    # Or simpler: Store the "latest" eligibility time for each name. When popping, check if the popped entry's time matches the latest known time for that name.
    
    # Let's maintain:
    # - `heap`: list of (-priority, time, name)
    # - `latest_time`: dict mapping name -> time (the time of the last ADD or BOOST for this task)
    # - `current_priority`: dict mapping name -> priority
    
    # On ADD name p:
    #   if name in current_priority: ERR
    #   else:
    #     current_priority[name] = p
    #     time_counter += 1
    #     latest_time[name] = time_counter
    #     heappush(heap, (-p, time_counter, name))
    #     OK
    
    # On BOOST name d:
    #   if name not in current_priority: ERR
    #   else:
    #     new_p = current_priority[name] + d
    #     current_priority[name] = new_p
    #     time_counter += 1
    #     latest_time[name] = time_counter
    #     heappush(heap, (-new_p, time_counter, name))
    #     OK
    
    # On RUN / PEEK:
    #   while heap is not empty:
    #     peek/pop top item (neg_p, t, name)
    #     if name not in current_priority: discard (stale due to RUN)
    #     elif t != latest_time[name]: discard (stale due to BOOST)
    #     else: found valid candidate.
    #       For RUN: remove from current_priority/latest_time, print name.
    #       For PEEK: print name without removing.
    #   If no valid candidate found: IDLE
    
    # Note: For PEEK, we shouldn't remove items from the heap permanently if they are stale? 
    # Usually, cleaning up stale items during PEEK is good for performance, but technically PEEK shouldn't modify the structure. 
    # However, since stale items are garbage, removing them is safe and beneficial. 
    
    heap = []
    current_priority = {}
    latest_time = {}
    time_counter = 0
    
    output_lines = []
    
    def get_top_valid():
        """Returns (name, priority) of the top valid element, or None if idle.
           Also cleans up stale elements from the heap."""
        while heap:
            neg_p, t, name = heap[0]
            if name not in current_priority:
                heappop(heap)
                continue
            if t != latest_time[name]:
                heappop(heap)
                continue
            return name, -neg_p
        return None
        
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
                latest_time[name] = time_counter
                heappush(heap, (-p, time_counter, name))
                output_lines.append("OK")
                
        elif cmd == 'RUN':
            res = get_top_valid()
            if res is None:
                output_lines.append("IDLE")
            else:
                name, _ = res
                heappop(heap) # Remove the valid one we found
                del current_priority[name]
                del latest_time[name]
                output_lines.append(name)
                
        elif cmd == 'PEEK':
            res = get_top_valid()
            if res is None:
                output_lines.append("IDLE")
            else:
                name, _ = res
                output_lines.append(name)
                
        elif cmd == 'BOOST':
            name = parts[1]
            d = int(parts[2])
            
            if name not in current_priority:
                output_lines.append("ERR")
            else:
                new_priority = current_priority[name] + d
                current_priority[name] = new_priority
                time_counter += 1
                latest_time[name] = time_counter
                heappush(heap, (-new_priority, time_counter, name))
                output_lines.append("OK")
                
        elif cmd == 'COUNT':
            output_lines.append(str(len(current_priority)))
    
    print('\n'.join(output_lines))

if __name__ == '__main__':
    main()
