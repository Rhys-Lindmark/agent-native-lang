import sys
import re

def parse_version(version_str):
    # Regex pattern for semantic version
    pattern = r'^(\d+)\.(\d+)\.(\d+)(?:-((?:[0-9A-Za-z-]+\.)*[0-9A-Za-z-]+))?(?:\+((?:[0-9A-Za-z-]+\.)*[0-9A-Za-z-]+))?$'
    match = re.fullmatch(pattern, version_str)
    if not match:
        return None

    major, minor, patch, prerelease, build = match.groups()

    # Check leading zeros in major, minor, patch
    if (len(major) > 1 and major[0] == '0') or \
       (len(minor) > 1 and minor[0] == '0') or \
       (len(patch) > 1 and patch[0] == '0'):
        return None

    # Parse prerelease
    prerelease_parts = []
    if prerelease:
        parts = prerelease.split('.')
        for part in parts:
            if part == '':
                return None  # empty part not allowed
            if part[0].isdigit():
                if len(part) > 1 and part[0] == '0':
                    return None  # leading zero in numeric identifier
                try:
                    num = int(part)
                    prerelease_parts.append(('num', num))
                except:
                    return None
            else:
                prerelease_parts.append(('str', part))

    return (int(major), int(minor), int(patch), prerelease_parts)

def compare_versions(v1, v2):
    # Compare major, minor, patch numerically
    for i in range(3):
        if v1[i] < v2[i]:
            return -1
        elif v1[i] > v2[i]:
            return 1

    # Compare prerelease
    p1 = v1[3]
    p2 = v2[3]

    # If both have prerelease or both don't
    if not p1 and not p2:
        return 0
    if not p1:
        return 1
    if not p2:
        return -1

    # Compare identifier by identifier
    for i in range(min(len(p1), len(p2))):
        type1, val1 = p1[i]
        type2, val2 = p2[i]
        if type1 == 'num' and type2 == 'num':
            if val1 < val2:
                return -1
            elif val1 > val2:
                return 1
        elif type1 == 'num':
            return -1
        elif type2 == 'num':
            return 1
        else:
            if val1 < val2:
                return -1
            elif val1 > val2:
                return 1

    # If all shared identifiers are equal, the shorter one is lower
    if len(p1) < len(p2):
        return -1
    elif len(p1) > len(p2):
        return 1
    else:
        return 0

def main():
    lines = sys.stdin.read().splitlines()
    valid_lines = []
    invalid_count = 0
    original_order = {}  # To preserve input order for equal versions

    for idx, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            continue

        original_order[idx] = stripped
        parsed = parse_version(stripped)
        if parsed is None:
            invalid_count += 1
        else:
            valid_lines.append((idx, stripped, parsed))

    # Sort valid lines by version, stable sort (preserves input order for equal keys)
    valid_lines.sort(key=lambda x: x[2])

    for _, line, _ in valid_lines:
        print(line)

    print(f"invalid {invalid_count}")

if __name__ == "__main__":
    main()
