import sys
from collections import OrderedDict

def main():
    data = sys.stdin.read().splitlines()
    if not data:
        return
    
    try:
        capacity = int(data[0].strip())
    except (ValueError, IndexError):
        print("ERR")
        sys.exit(0)
    
    # LRU cache using OrderedDict for O(1) operations
    # Most recently used is at the end, least recently used is at the beginning
    cache = OrderedDict()
    
    output_lines = []
    
    for line in data[1:]:
        line = line.strip()
        if not line:
            continue
        
        parts = line.split()
        if len(parts) < 2:
            continue
        
        op = parts[0]
        
        if op == "GET":
            if len(parts) < 2:
                continue
            k = parts[1]
            
            if capacity == 0:
                output_lines.append("-1")
                continue
            
            if k in cache:
                # Move to most recently used (end of OrderedDict)
                cache.move_to_end(k)
                output_lines.append(str(cache[k]))
            else:
                output_lines.append("-1")
        
        elif op == "PUT":
            if len(parts) < 3:
                continue
            k = parts[1]
            v = parts[2]
            
            if capacity == 0:
                continue
            
            if k in cache:
                # Update value and move to most recently used
                cache[k] = v
                cache.move_to_end(k)
            else:
                # Add new entry
                cache[k] = v
                
                # If over capacity, evict least recently used (first item)
                if len(cache) > capacity:
                    cache.popitem(last=False)
        
        # Other commands are ignored
    
    sys.stdout.write("\n".join(output_lines))
    if output_lines:
        sys.stdout.write("\n")
    
    sys.exit(0)

if __name__ == "__main__":
    main()
