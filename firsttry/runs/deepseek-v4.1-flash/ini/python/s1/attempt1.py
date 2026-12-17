import sys

def main():
    data = sys.stdin.read().split('\n')
    # remove trailing empty line artifact from final newline
    if data and data[-1] == '':
        data = data[:-1]
    
    sections = {}  # name -> dict key->value
    section_order = []  # not really needed
    current_section = None
    err_line = None
    
    def valid_name(name):
        if len(name) == 0:
            return False
        for c in name:
            if not (c.isalnum() and c.isascii() or c in '_.-'):
                return False
        return True
    
    split_idx = None
    for i, line in enumerate(data):
        if line == '---':
            split_idx = i
            break
    
    if split_idx is None:
        config_lines = data
        query_lines = []
    else:
        config_lines = data[:split_idx]
        query_lines = data[split_idx+1:]
    
    for i, line in enumerate(config_lines):
        lineno = i + 1
        stripped = line.strip()
        if stripped == '':
            continue
        if stripped[0] in ';#':
            continue
        if stripped.startswith('[') and stripped.endswith(']'):
            name = stripped[1:-1].strip()
            if not valid_name(name):
                err_line = lineno
                break
            if name not in sections:
                sections[name] = {}
            current_section = name
            continue
        if '=' in stripped:
            if current_section is None:
                err_line = lineno
                break
            key, _, value = stripped.partition('=')
            key = key.strip()
            value = value.strip()
            if not valid_name(key):
                err_line = lineno
                break
            sections[current_section][key] = value
            continue
        err_line = lineno
        break
    
    if err_line is not None:
        sys.stdout.write(f"ERR {err_line}\n")
        return
    
    out = []
    for q in query_lines:
        if q == '':
            continue
        parts = q.split(' ')
        if parts[0] == 'GET':
            sec, key = parts[1], parts[2]
            if sec not in sections or key not in sections[sec]:
                out.append('MISSING')
            else:
                out.append(sections[sec][key])
        elif parts[0] == 'KEYS':
            sec = parts[1]
            if sec not in sections:
                out.append('MISSING')
            else:
                keys = sorted(sections[sec].keys())
                if not keys:
                    out.append('(none)')
                else:
                    out.append(' '.join(keys))
    
    if out:
        sys.stdout.write('\n'.join(out) + '\n')

main()
