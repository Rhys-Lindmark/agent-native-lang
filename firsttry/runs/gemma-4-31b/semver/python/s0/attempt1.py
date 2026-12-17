import sys
import re

def is_numeric(s):
    return s.isdigit()

def parse_version(line):
    # Regex for SemVer 2.0.0
    # MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
    # No leading zeros for numbers unless the number is exactly '0'
    pattern = r'^(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+([0-9A-Za-z.-]+))?$'
    match = re.match(pattern, line)
    if not match:
        return None

    major_s, minor_s, patch_s, prerelease_s, build_s = match.groups()

    # Validate leading zeros for MAJOR, MINOR, PATCH
    for s in [major_s, minor_s, patch_s]:
        if len(s) > 1 and s[0] == '0':
            return None

    # Validate PRERELEASE
    prerelease_parts = []
    if prerelease_s:
        parts = prerelease_s.split('.')
        for p in parts:
            if not p: return None # Empty identifier
            if is_numeric(p):
                if len(p) > 1 and p[0] == '0':
                    return None
            prerelease_parts.append(p)

    # Validate BUILD
    if build_s:
        parts = build_s.split('.')
        for p in parts:
            if not p: return None # Empty identifier

    return {
        'major': int(major_s),
        'minor': int(minor_s),
        'patch': int(patch_s),
        'prerelease': prerelease_parts,
        'original': line
    }

def compare_versions(v1, v2):
    # Returns -1 if v1 < v2, 1 if v1 > v2, 0 if equal
    if v1['major'] != v2['major']:
        return -1 if v1['major'] < v2['major'] else 1
    if v1['minor'] != v2['minor']:
        return -1 if v1['minor'] < v2['minor'] else 1
    if v1['patch'] != v2['patch']:
        return -1 if v1['patch'] < v2['patch'] else 1

    # Prerelease precedence
    # Version with prerelease is LOWER than one without
    if v1['prerelease'] and not v2['prerelease']:
        return -1
    if not v1['prerelease'] and v2['prerelease']:
        return 1
    if not v1['prerelease'] and not v2['prerelease']:
        return 0

    # Both have prereleases, compare identifier by identifier
    for p1, p2 in zip(v1['prerelease'], v2['prerelease']):
        num1, num2 = is_numeric(p1), is_numeric(p2)
        if num1 and num2:
            n1, n2 = int(p1), int(p2)
            if n1 != n2:
                return -1 if n1 < n2 else 1
        elif not num1 and not num2:
            if p1 != p2:
                return -1 if p1 < p2 else 1
        else:
            # Numeric identifiers are lower than non-numeric
            return -1 if num1 else 1
            
    # If all shared identifiers are equal, the one with fewer identifiers is lower
    if len(v1['prerelease']) != len(v2['prerelease']):
        return -1 if len(v1['prerelease']) < len(v2['prerelease']) else 1
    
    return 0

class VersionWrapper:
    def __init__(self, data, index):
        self.data = data
        self.index = index
    def __lt__(self, other):
        cmp = compare_versions(self.data, other.data)
        if cmp != 0:
            return cmp < 0
        return self.index < other.index

def main():
    lines = sys.stdin.readlines()
    valid_versions = []
    invalid_count = 0
    
    for i, line in enumerate(lines):
        line = line.rstrip('\n\r')
        if not line:
            continue
        
        parsed = parse_version(line)
        if parsed:
            valid_versions.append(VersionWrapper(parsed, i))
        else:
            invalid_count += 1
            
    valid_versions.sort()
    
    for v in valid_versions:
        print(v.data['original'])
        
    if invalid_count > 0 or (not valid_versions and invalid_count == 0 and any(l.strip() for l in lines)):
        # Note: the task says print invalid K, usually implies always if K > 0
        pass
    
    # The prompt asks to print "invalid K" at the end.
    print(f"invalid {invalid_count}")

if __name__ == "__main__":
    main()
