import sys
import re

def solve():
    # Read all lines from stdin
    lines = sys.stdin.readlines()
    
    # State for config parsing
    config = {} # {section_name: {key: value}}
    current_section = None
    
    # Regex for valid names: A-Z, a-z, 0-9, _, ., -
    name_pattern = re.compile(r'^[A-Za-z0-9_.-]+$')
    
    config_done = False
    line_num = 0
    
    for line in lines:
        line_num += 1
        raw_line = line.rstrip('\n\r')
        
        # Check if we reached the query separator
        if not config_done and raw_line == '---':
            config_done = True
            continue
            
        if not config_done:
            # --- Parsing Config ---
            stripped = raw_line.strip()
            
            # Skip empty lines
            if not stripped:
                continue
            
            # Skip comments (leading whitespace allowed)
            if raw_line.lstrip().startswith(';') or raw_line.lstrip().startswith('#'):
                continue
            
            # Section Header
            if stripped.startswith('[') and stripped.endswith(']'):
                name = stripped[1:-1].strip()
                if not name or not name_pattern.match(name):
                    print(f"ERR {line_num}")
                    return
                if name not in config:
                    config[name] = {}
                current_section = name
                continue
            
            # Entry
            if '=' in stripped:
                if current_section is None:
                    print(f"ERR {line_num}")
                    return
                
                parts = stripped.split('=', 1)
                key = parts[0].strip()
                value = parts[1].strip()
                
                if not key or not name_pattern.match(key):
                    print(f"ERR {line_num}")
                    return
                
                config[current_section][key] = value
                continue
            
            # If it reaches here, the line is invalid
            print(f"ERR {line_num}")
            return
        else:
            # --- Handling Queries ---
            tokens = raw_line.split()
            if not tokens:
                continue
                
            cmd = tokens[0]
            if cmd == 'GET':
                if len(tokens) < 3: continue
                section, key = tokens[1], tokens[2]
                if section in config and key in config[section]:
                    print(config[section][key])
                else:
                    print("MISSING")
            elif cmd == 'KEYS':
                if len(tokens) < 2: continue
                section = tokens[1]
                if section in config:
                    keys = config[section].keys()
                    if not keys:
                        print("(none)")
                    else:
                        # Sorted by byte value (standard sorted() on strings)
                        print(" ".join(sorted(list(keys))))
                else:
                    print("MISSING")

if __name__ == "__main__":
    solve()

