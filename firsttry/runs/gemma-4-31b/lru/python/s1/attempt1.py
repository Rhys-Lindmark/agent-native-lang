import sys
from collections import OrderedDict

def solve():
    # Read all input lines from stdin
    input_data = sys.stdin.read().splitlines()
    if not input_data:
        return

    # First line is the capacity C
    try:
        capacity = int(input_data[0].strip())
    except (ValueError, IndexError):
        return

    # OrderedDict is perfect for LRU: 
    # It maintains insertion order. 
    # Moving an item to the end marks it as Most Recently Used.
    # Popping from the start removes the Least Recently Used.
    cache = OrderedDict()

    for line in input_data[1:]:
        parts = line.split()
        if not parts:
            continue
        
        command = parts[0]
        
        if command == "PUT":
            if len(parts) < 3:
                continue
            key, value = parts[1], parts[2]
            
            if capacity <= 0:
                continue
                
            if key in cache:
                # Move to end to mark as MRU
                cache.move_to_end(key)
            
            cache[key] = value
            
            # Evict if capacity exceeded
            if len(cache) > capacity:
                # last=False pops the first item (FIFO/LRU)
                cache.popitem(last=False)
                
        elif command == "GET":
            if len(parts) < 2:
                continue
            key = parts[1]
            
            if key in cache:
                # Mark as MRU and print value
                cache.move_to_end(key)
                print(cache[key])
            else:
                print("-1")

if __name__ == "__main__":
    solve()

