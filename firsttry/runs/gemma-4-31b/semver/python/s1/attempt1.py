import sys
import re

def is_numeric(s):
    return s.isdigit()

def validate_part(s):
    """Checks if a MAJOR, MINOR, or PATCH part is valid (no leading zeros unless 0)."""
    if not s.isdigit():
        return False
    if len(s) > 1 and s[0] == '0':
        return False
    return True

def validate_prerelease_id(s):
    """Checks if a PRERELEASE identifier is valid."""
    if not s:
        return False
    if not re.fullmatch(r'[0-9A-Za-z-]+', s):
        return False
    if is_numeric(s):
        if len(s) > 1 and s[0] == '0':
            return False
    return True

def validate_build_id(s):
    """Checks if a BUILD identifier is valid."""
    if not s:
        return False
    return bool(re.fullmatch(r'[0-9A-Za-z-]+', s))

def parse_version(line):
    # Regex to split the version into its core components
    # Group 1: Version core (M.M.P), Group 2: Prerelease, Group 3: Build
    match = re.fullmatch(r'^([0-9.]+)(?:-([0-9A-Za-z.-]*))?(?:\+([0-9A-Za-z.-]*))?$', line)
    if not match:
        return None

    core, pre, build = match.groups()

    # Validate Core
    core_parts = core.split('.')
    if len(core_parts) != 3:
        return None
    for p in core_parts:
        if not validate_part(p):
            return None
    
    # Convert core to integers for comparison
    major_minor_patch = tuple(map(int, core_parts))

    # Validate Prerelease
    pre_tuple = None
    if pre is not None:
        if not pre: return None
        pre_ids = pre.split('.')
        processed_pre = []
        for pid in pre_ids:
            if not validate_prerelease_id(pid):
                return None
            # Store as int if numeric for comparison, else string
            processed_pre.append(int(pid) if is_numeric(pid) else pid)
        pre_tuple = tuple(processed_pre)

    # Validate Build
    if build is not None:
        if not build: return None
        build_ids = build.split('.')
        for bid in build_ids:
            if not validate_build_id(bid):
                return None

    return (major_minor_patch, pre_tuple)

def compare_versions(v1, v2):
    # v1, v2 are tuples: ( (M, M, P), (pre_tuple or None) )
    core1, pre1 = v1
    core2, pre2 = v2

    # 1. Compare Core
    if core1 != core2:
        return (core1 > core2) - (core1 < core2)

    # 2. Prerelease presence
    # A version with a prerelease is lower than one without
    if pre1 is not None and pre2 is None:
        return -1
    if pre1 is None and pre2 is not None:
        return 1
    if pre1 is None and pre2 is None:
        return 0

    # 3. Compare Prerelease identifiers
    for p1, p2 in zip(pre1, pre2):
        # Numeric identifiers compare numerically
        # Non-numeric compare by ASCII
        # Numeric < Non-numeric
        type1 = 0 if isinstance(p1, int) else 1
        type2 = 0 if isinstance(p2, int) else 1
        
        if type1 != type2:
            return type1 - type2
        if p1 != p2:
            return (p1 > p2) - (p1 < p2)
            
    # 4. Fewer identifiers is lower
    return len(pre1) - len(pre2)

def main():
    lines = sys.stdin.readlines()
    valid_entries = []
    invalid_count = 0

    for line in lines:
        line = line.strip('\n\r')
        if not line:
            continue
        
        parsed = parse_version(line)
        if parsed is None:
            invalid_count += 1
        else:
            # store (parsed_key, original_index, original_string)
            valid_entries.append((parsed, len(valid_entries), line))

    # Sort using the custom comparison logic
    # Python's sort is stable, so we only need to provide the precedence key
    from functools import cmp_to_key
    
    # The key is the parsed tuple (core, pre)
    valid_entries.sort(key=cmp_to_key(lambda a, b: compare_versions(a[0], b[0])))

    for entry in valid_entries:
        print(entry[2])
    
    print(f"invalid {invalid_count}")

if __name__ == "__main__":
    main()
