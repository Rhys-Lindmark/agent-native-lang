import sys
import re

def is_valid_name(name):
    """Check if name consists only of A-Z, a-z, 0-9, _, ., - and has at least one character."""
    if not name:
        return False
    pattern = r'^[A-Za-z0-9_.\-]+$'
    return bool(re.match(pattern, name))

def main():
    input_lines = sys.stdin.read().splitlines()
    
    # Find the separator line '---'
    sep_index = None
    for i, line in enumerate(input_lines):
        if line == '---':
            sep_index = i
            break
    
    if sep_index is not None:
        config_lines = input_lines[:sep_index]
        query_lines = input_lines[sep_index+1:]
    else:
        config_lines = input_lines
        query_lines = []
    
    # Parse config
    sections = {}  # section_name -> {key: value}
    current_section = None
    error_line = None
    
    for idx, raw_line in enumerate(config_lines):
        line_num = idx + 1  # 1-based
        
        trimmed = raw_line.strip()
        
        # Skip empty lines
        if trimmed == '':
            continue
        
        # Skip comments
        if trimmed[0] in (';', '#'):
            continue
        
        # Check for section header
        if trimmed.startswith('[') and trimmed.endswith(']'):
            inner = trimmed[1:-1].strip()
            if not is_valid_name(inner):
                error_line = line_num
                break
            current_section = inner
            if current_section not in sections:
                sections[current_section] = {}
            continue
        
        # Check for entry (contains '=')
        if '=' in trimmed:
            if current_section is None:
                error_line = line_num
                break
            
            # Split on first '='
            eq_pos = trimmed.index('=')
            key_part = trimmed[:eq_pos].strip()
            value_part = trimmed[eq_pos+1:].strip()
            
            if not is_valid_name(key_part):
                error_line = line_num
                break
            
            sections[current_section][key_part] = value_part
            continue
        
        # If none of the above, it's invalid
        error_line = line_num
        break
    
    if error_line is not None:
        print(f"ERR {error_line}")
        sys.exit(0)
    
    # Process queries
    output_lines = []
    for qline in query_lines:
        parts = qline.split(' ', 2)
        if len(parts) < 2:
            continue
        
        cmd = parts[0]
        
        if cmd == 'GET':
            if len(parts) < 3:
                continue
            section = parts[1]
            key = parts[2]
            if section in sections and key in sections[section]:
                output_lines.append(sections[section][key])
            else:
                output_lines.append("MISSING")
        
        elif cmd == 'KEYS':
            section = parts[1]
            if section not in sections:
                output_lines.append("MISSING")
            else:
                keys = sorted(sections[section].keys())
                if not keys:
                    output_lines.append("(none)")
                else:
                    output_lines.append(' '.join(keys))
    
    if output_lines:
        print('\n'.join(output_lines))
    
    sys.exit(0)

if __name__ == '__main__':
    main()
