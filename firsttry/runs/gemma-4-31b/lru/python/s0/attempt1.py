import sys
from collections import OrderedDict

def solve():
    # Read all input lines
    lines = sys.stdin.read().splitlines()
    if not lines:
        return

    try:
        # First line is the capacity C
        capacity = int(lines[0].strip())
    except (ValueError, IndexError):
        return

    # OrderedDict is perfect for LRU because it maintains insertion order.
    # We can move an item to the end to mark it as most recently used.
    cache = OrderedDict()

    for line in lines[1:]:
        parts = line.split()
        if not parts:
            continue
        
        command = parts[0]
        
        if command == 'PUT':
            if len(parts) < 3:
                continue
            key = parts[1]
            value = parts[2]
            
            if capacity <= 0:
                continue
                
            if key in cache:
                # Move to end to mark as MRU
                cache.move_to_end(key)
            
            cache[key] = value
            
            # Check if we exceeded capacity
            if len(cache) > capacity:
                # popitem(last=False) removes the first item (LRU)
                cache.popitem(last=False)
                
        elif command == 'GET':
            if len(parts) < 2:
                continue
            key = parts[1]
            
            if key in cache:
                # Mark as MRU and return value
                cache.move_to_end(key)
                sys.stdout.write(cache[key] + '\n')
            else:
                sys.stdout.write('-1\n')

if __name__ == "__main__":
    solve()
