import sys
import re

def solve():
    lines = sys.stdin.readlines()
    
    config_data = {}
    current_section = None
    
    # Regex for valid names: one or more A-Z, a-z, 0-9, _, ., -
    name_pattern = re.compile(r'^[A-Za-z0-9._-]+$')
    
    config_phase = True
    line_num = 0
    
    for line in lines:
        line_num += 1
        raw_line = line.rstrip('\n\r')
        
        if config_phase:
            # Check for separator
            if raw_line == '---':
                config_phase = False
                continue
            
            # Handle whitespace and empty lines
            stripped = raw_line.strip()
            if not stripped:
                continue
            
            # Handle comments
            # "after leading whitespace, the first character is ; or #"
            # We need to check the first non-whitespace character of the original line
            lstripped = raw_line.lstrip()
            if lstripped and (lstripped[0] == ';' or lstripped[0] == '#'):
                continue
            
            # Section header
            if stripped.startswith('[') and stripped.endswith(']'):
                section_name = stripped[1:-1].strip()
                if not name_pattern.match(section_name):
                    print(f"ERR {line_num}")
                    return
                if section_name not in config_data:
                    config_data[section_name] = {}
                current_section = section_name
                continue
            
            # Entry
            if '=' in stripped:
                if current_section is None:
                    print(f"ERR {line_num}")
                    return
                
                parts = stripped.split('=', 1)
                key = parts[0].strip()
                value = parts[1].strip()
                
                if not name_pattern.match(key):
                    print(f"ERR {line_num}")
                    return
                
                config_data[current_section][key] = value
                continue
            
            # If it reaches here, the line is invalid
            print(f"ERR {line_num}")
            return
        else:
            # Query phase
            query = raw_line.strip()
            if not query:
                continue
                
            tokens = query.split(' ')
            cmd = tokens[0]
            
            if cmd == 'GET':
                if len(tokens) < 3: continue
                sec, key = tokens[1], tokens[2]
                if sec in config_data and key in config_data[sec]:
                    print(config_data[sec][key])
                else:
                    print("MISSING")
            elif cmd == 'KEYS':
                if len(tokens) < 2: continue
                sec = tokens[1]
                if sec in config_data:
                    keys = sorted(config_data[sec].keys())
                    if not keys:
                        print("(none)")
                    else:
                        print(" ".join(keys))
                else:
                    print("MISSING")

if __name__ == "__main__":
    solve()
