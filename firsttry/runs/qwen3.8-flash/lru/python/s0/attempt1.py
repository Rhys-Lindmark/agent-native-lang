import sys
from collections import OrderedDict

def main():
    data = sys.stdin.read().splitlines()
    if not data:
        return
    
    C = int(data[0].strip())
    
    # Use an OrderedDict to implement LRU cache
    # Most recently used is at the end, least recently used at the beginning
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
            k = parts[1]
            if k in cache:
                value = cache[k]
                # Move to end (most recently used)
                cache.move_to_end(k)
                output_lines.append(str(value))
            else:
                output_lines.append("-1")
        
        elif op == "PUT":
            if len(parts) < 3:
                continue
            k = parts[1]
            v = parts[2]
            
            if C == 0:
                # Nothing is ever stored
                continue
            
            if k in cache:
                # Update value and move to end
                cache[k] = v
                cache.move_to_end(k)
            else:
                # Add new entry
                if len(cache) >= C:
                    # Evict least recently used (first item)
                    cache.popitem(last=False)
                cache[k] = v
    
    print("\n".join(output_lines))

if __name__ == "__main__":
    main()
