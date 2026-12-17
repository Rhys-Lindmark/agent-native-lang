import sys
import re

def main():
    lines = sys.stdin.read().splitlines()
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

    config_lines = config_lines
    query_lines = query_lines

    # Parse config
    sections = {}
    current_section = None
    error_line = None

    section_pattern = re.compile(r'^\[([A-Za-z0-9_\.\-]+)\]$')
    entry_pattern = re.compile(r'^([A-Za-z0-9_\.\-]+)\s*=\s*(.*)$')

    for i, line in enumerate(config_lines, 1):
        trimmed = line.strip()
        if not trimmed or trimmed.startswith(';') or trimmed.startswith('#'):
            continue

        match_section = section_pattern.match(trimmed)
        if match_section:
            section_name = match_section.group(1)
            if section_name not in sections:
                sections[section_name] = {}
            current_section = section_name
            continue

        match_entry = entry_pattern.match(trimmed)
        if match_entry:
            if current_section is None:
                error_line = i
                break
            key = match_entry.group(1)
            value = match_entry.group(2).strip()
            sections[current_section][key] = value
            continue

        # If we get here, the line is invalid
        error_line = i
        break

    if error_line is not None:
        print(f"ERR {error_line}")
        return

    # Process queries
    for line in query_lines:
        parts = line.split()
        if not parts:
            continue

        if parts[0] == 'GET':
            if len(parts) != 3:
                # According to task, queries are always well-formed, so this shouldn't happen
                continue
            section, key = parts[1], parts[2]
            if section in sections and key in sections[section]:
                print(sections[section][key])
            else:
                print("MISSING")

        elif parts[0] == 'KEYS':
            if len(parts) != 2:
                # According to task, queries are always well-formed, so this shouldn't happen
                continue
            section = parts[1]
            if section in sections:
                keys = sorted(sections[section].keys())
                if keys:
                    print(' '.join(keys))
                else:
                    print('(none)')
            else:
                print("MISSING")

if __name__ == '__main__':
    main()
