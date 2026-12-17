import sys
import re

def is_valid_numeric(s):
    """Check if s is a valid numeric identifier (no leading zeros unless it's '0')."""
    if not s:
        return False
    if not all(c.isdigit() for c in s):
        return False
    if len(s) > 1 and s[0] == '0':
        return False
    return True

def parse_prerelease(pre_str):
    """Parse prerelease string into list of identifiers. Returns None if invalid."""
    if pre_str == "":
        return []
    parts = pre_str.split('.')
    for part in parts:
        if not part:
            return None
        # Check if all characters are alphanumeric or hyphen
        if not all(c.isalnum() or c == '-' for c in part):
            return None
        # If it's purely digits, check no leading zero
        if all(c.isdigit() for c in part):
            if not is_valid_numeric(part):
                return None
    return parts

def parse_build(build_str):
    """Parse build string into list of identifiers. Returns None if invalid."""
    if build_str == "":
        return []
    parts = build_str.split('.')
    for part in parts:
        if not part:
            return None
        # Check if all characters are alphanumeric or hyphen
        if not all(c.isalnum() or c == '-' for c in part):
            return None
    return parts

def validate_version(line):
    """
    Validate a version string according to SemVer rules.
    Returns True if valid, False otherwise.
    """
    if not line:
        return False
    
    # Split off build metadata first (+BUILD)
    # Build metadata starts with '+'
    plus_idx = line.find('+')
    if plus_idx != -1:
        main_part = line[:plus_idx]
        build_part = line[plus_idx+1:]
        # Validate build part
        if build_part == "":
            return False
        if parse_build(build_part) is None:
            return False
    else:
        main_part = line
    
    # Now split off prerelease (-PRERELEASE) from main_part
    # Prerelease starts with '-' after the MAJOR.MINOR.PATCH
    # We need to find the last '-' that separates prerelease? No, prerelease can contain '-'.
    # Actually, the format is MAJOR.MINOR.PATCH[-PRERELEASE]
    # So we look for '-' in main_part. But MAJOR.MINOR.PATCH themselves don't have '-'.
    # The first '-' in main_part (after the three dot-separated numbers) marks start of prerelease.
    
    # Let's split main_part by '.' first to get potential major.minor.patch
    # But prerelease can also contain dots. So this is tricky.
    
    # Better approach: use regex or careful parsing.
    # Pattern: ^(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?$
    
    # Let's try regex-based validation which is cleaner.
    pattern = r'^(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+([0-9A-Za-z.-]+))?$'
    match = re.match(pattern, line)
    if not match:
        return False
    
    major_s, minor_s, patch_s, pre_s, build_s = match.groups()
    
    # Validate no leading zeros in major, minor, patch (unless it's just "0")
    if not is_valid_numeric(major_s):
        return False
    if not is_valid_numeric(minor_s):
        return False
    if not is_valid_numeric(patch_s):
        return False
    
    # Validate prerelease if present
    if pre_s is not None:
        if pre_s == "":
            return False
        parts = pre_s.split('.')
        for part in parts:
            if not part:
                return False
            # Each identifier must be non-empty run of [0-9A-Za-z-]
            if not all(c.isalnum() or c == '-' for c in part):
                return False
            # If numeric only, no leading zeros
            if all(c.isdigit() for c in part):
                if not is_valid_numeric(part):
                    return False
    
    # Validate build if present
    if build_s is not None:
        if build_s == "":
            return False
        parts = build_s.split('.')
        for part in parts:
            if not part:
                return False
            if not all(c.isalnum() or c == '-' for c in part):
                return False
    
    return True

def compare_versions(v1_line, v2_line):
    """
    Compare two valid version lines. Return negative if v1 < v2, positive if v1 > v2, 0 if equal precedence.
    """
    def parse_components(line):
        # Extract major, minor, patch, prerelease identifiers
        # Remove build metadata for comparison
        plus_idx = line.find('+')
        if plus_idx != -1:
            core = line[:plus_idx]
        else:
            core = line
        
        # Find prerelease
        dash_idx = core.find('-')
        if dash_idx != -1:
            ver_part = core[:dash_idx]
            pre_part = core[dash_idx+1:]
            has_pre = True
        else:
            ver_part = core
            pre_part = ""
            has_pre = False
        
        parts = ver_part.split('.')
        major = int(parts[0])
        minor = int(parts[1])
        patch = int(parts[2])
        
        if has_pre:
            pre_ids = pre_part.split('.')
        else:
            pre_ids = []
        
        return major, minor, patch, has_pre, pre_ids
    
    m1, mi1, p1, hp1, pi1 = parse_components(v1_line)
    m2, mi2, p2, hp2, pi2 = parse_components(v2_line)
    
    # Compare major, minor, patch numerically
    if m1 != m2:
        return m1 - m2
    if mi1 != mi2:
        return mi1 - mi2
    if p1 != p2:
        return p1 - p2
    
    # If one has prerelease and other doesn't
    if hp1 and not hp2:
        return -1  # v1 lower
    if not hp1 and hp2:
        return 1   # v1 higher
    if not hp1 and not hp2:
        return 0
    
    # Both have prerelease, compare identifier by identifier
    min_len = min(len(pi1), len(pi2))
    for i in range(min_len):
        id1 = pi1[i]
        id2 = pi2[i]
        
        num1 = id1.isdigit()
        num2 = id2.isdigit()
        
        if num1 and num2:
            # Both numeric
            n1 = int(id1)
            n2 = int(id2)
            if n1 != n2:
                return n1 - n2
        elif num1 and not num2:
            # Numeric is lower than non-numeric
            return -1
        elif not num1 and num2:
            return 1
        else:
            # Both non-numeric, compare ASCII
            if id1 != id2:
                return -1 if id1 < id2 else 1
    
    # All shared identifiers equal, fewer identifiers is lower
    if len(pi1) != len(pi2):
        return len(pi1) - len(pi2)
    
    return 0

class VersionWrapper:
    def __init__(self, line, index):
        self.line = line
        self.index = index
    
    def __lt__(self, other):
        cmp = compare_versions(self.line, other.line)
        if cmp != 0:
            return cmp < 0
        return self.index < other.index
    
    def __eq__(self, other):
        return compare_versions(self.line, other.line) == 0 and self.index == other.index

def main():
    lines = sys.stdin.read().splitlines()
    
    valid_lines = []
    invalid_count = 0
    
    for idx, line in enumerate(lines):
        # Skip empty lines
        if line == "":
            continue
        
        if validate_version(line):
            valid_lines.append(VersionWrapper(line, idx))
        else:
            invalid_count += 1
    
    # Sort stable by precedence, keeping input order for ties
    valid_lines.sort(key=lambda x: x.index)  # First sort by original index for stability
    # Actually, Python's sort is stable, so if we sort by precedence only, 
    # items with equal precedence retain their relative order from before the sort.
    # But our __lt__ already handles tie-breaking by index, so we can just sort normally.
    valid_lines.sort()
    
    for vw in valid_lines:
        print(vw.line)
    
    print(f"invalid {invalid_count}")

if __name__ == "__main__":
    main()
