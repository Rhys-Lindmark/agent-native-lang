import sys
import re

def is_valid_name(name: str) -> bool:
    """Check if name consists of one or more characters from A-Z, a-z, 0-9, _, ., -"""
    if not name:
        return False
    pattern = re.compile(r'^[A-Za-z0-9_.\-]+$')
    return bool(pattern.match(name))

def main():
    input_data = sys.stdin.read()
    lines = input_data.splitlines()
    
    # Find the --- separator line
    sep_index = None
    for i, line in enumerate(lines):
        if line == '---':
            sep_index = i
            break
    
    if sep_index is not None:
        config_lines = lines[:sep_index]
        query_lines = lines[sep_index + 1:]
    else:
        config_lines = lines
        query_lines = []
    
    # Parse config
    # We need to track section names and their keys/values
    # Use a dictionary: {section_name: {key: value}}
    sections = {}
    current_section = None
    
    error_line = None
    
    for idx, raw_line in enumerate(config_lines):
        line_num = idx + 1  # 1-based
        
        stripped = raw_line.strip()
        
        # Empty or only whitespace: skip
        if stripped == '':
            continue
        
        # Comment: first char after leading whitespace is ; or #
        if stripped.startswith(';') or stripped.startswith('#'):
            continue
        
        # Section header: [name]
        if stripped.startswith('[') and stripped.endswith(']'):
            inner = stripped[1:-1].strip()
            if not is_valid_name(inner):
                error_line = line_num
                break
            current_section = inner
            if current_section not in sections:
                sections[current_section] = {}
            continue
        
        # Entry: contains =
        if '=' in stripped:
            # Key is text before first =, trimmed; value is text after it, trimmed
            eq_pos = stripped.index('=')
            key_part = stripped[:eq_pos].strip()
            value_part = stripped[eq_pos+1:].strip()
            
            # Must have a current section (entry before any section header is invalid)
            if current_section is None:
                error_line = line_num
                break
            
            if not is_valid_name(key_part):
                error_line = line_num
                break
            
            # Replace earlier value if key repeats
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
        parts = qline.split()
        if len(parts) < 2:
            continue  # Shouldn't happen per spec ("always well-formed")
        
        cmd = parts[0]
        
        if cmd == 'GET':
            if len(parts) != 3:
                continue
            sec = parts[1]
            key = parts[2]
            if sec in sections and key in sections[sec]:
                output_lines.append(sections[sec][key])
            else:
                output_lines.append("MISSING")
        
        elif cmd == 'KEYS':
            if len(parts) != 2:
                continue
            sec = parts[1]
            if sec in sections:
                keys = sorted(sections[sec].keys())
                if not keys:
                    output_lines.append("(none)")
                else:
                    output_lines.append(" ".join(keys))
            else:
                output_lines.append("MISSING")
    
    for line in output_lines:
        print(line)

if __name__ == '__main__':
    main()
