import sys

def main():
    lines = [line.rstrip('\n') for line in sys.stdin]
    config_lines = []
    query_lines = []
    separator_found = False
    for line in lines:
        if line == '---':
            separator_found = True
            break
        config_lines.append(line)
    if not separator_found:
        query_lines = []
    else:
        query_lines = lines[len(config_lines) + 1:]

    config = {}
    current_section = None
    line_no = 1

    for line in config_lines:
        trimmed = line.strip()
        if trimmed == '':
            line_no += 1
            continue
        if trimmed[0] in ';#':
            line_no += 1
            continue

        if trimmed.startswith('[') and trimmed.endswith(']'):
            section_name = trimmed[1:-1].strip()
            if not section_name:
                print(f"ERR {line_no}")
                return
            if not all(c.isalnum() or c in '_.-' for c in section_name):
                print(f"ERR {line_no}")
                return
            current_section = section_name
            if current_section not in config:
                config[current_section] = {}
            line_no += 1
            continue

        if '=' in trimmed:
            if current_section is None:
                print(f"ERR {line_no}")
                return
            key_end = trimmed.find('=')
            key = trimmed[:key_end].strip()
            value = trimmed[key_end + 1:].strip()
            if not key:
                print(f"ERR {line_no}")
                return
            if not all(c.isalnum() or c in '_.-' for c in key):
                print(f"ERR {line_no}")
                return
            config[current_section][key] = value
            line_no += 1
            continue

        print(f"ERR {line_no}")
        return

    for query in query_lines:
        parts = query.split()
        if not parts:
            continue
        if parts[0] == 'GET':
            if len(parts) != 3:
                continue
            section, key = parts[1], parts[2]
            if section not in config or key not in config[section]:
                print("MISSING")
            else:
                print(config[section][key])
        elif parts[0] == 'KEYS':
            if len(parts) != 2:
                continue
            section = parts[1]
            if section not in config or not config[section]:
                print("(none)")
            else:
                keys = sorted(config[section].keys())
                print(' '.join(keys))
        else:
            pass

if __name__ == '__main__':
    main()
