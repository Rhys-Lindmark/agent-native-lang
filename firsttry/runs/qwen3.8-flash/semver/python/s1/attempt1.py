import sys
import re

def is_valid_numeric_part(s):
    """Check if s is a valid MAJOR, MINOR, or PATCH part: decimal integer with no leading zero (0 itself is fine)."""
    if not s:
        return False
    if not s.isdigit():
        return False
    # No leading zero unless the number is exactly "0"
    if len(s) > 1 and s[0] == '0':
        return False
    return True

def is_valid_prerelease_identifier(s):
    """Check if s is a valid prerelease identifier."""
    if not s:
        return False
    # Must be non-empty run of [0-9A-Za-z-]
    if not re.fullmatch(r'[0-9A-Za-z\-]+', s):
        return False
    # If it's all digits, no leading zero allowed (unless it's just "0")
    if s.isdigit():
        if len(s) > 1 and s[0] == '0':
            return False
    return True

def is_valid_build_identifier(s):
    """Check if s is a valid build identifier."""
    if not s:
        return False
    # Must be non-empty run of [0-9A-Za-z-]
    if not re.fullmatch(r'[0-9A-Za-z\-]+', s):
        return False
    return True

def parse_version(line):
    """
    Parse a version string. Returns None if invalid, otherwise returns a tuple:
    (major, minor, patch, prerelease_str_or_None, original_line)
    
    major, minor, patch are integers for comparison purposes.
    prerelease_str is the raw prerelease string (without -) or None.
    """
    line = line.strip('\n')
    if not line:
        return None
    
    # Check for spaces - they are not allowed
    if ' ' in line:
        return None
    
    # Split off build metadata first (+BUILD)
    # Build metadata starts with + and continues to end
    build_part = None
    main_part = line
    
    plus_idx = line.find('+')
    if plus_idx != -1:
        build_part = line[plus_idx+1:]
        main_part = line[:plus_idx]
        
        # Validate build identifiers
        if not build_part:
            return None
        build_ids = build_part.split('.')
        for bid in build_ids:
            if not is_valid_build_identifier(bid):
                return None
    
    # Now split off prerelease (-PRERELEASE) from main_part
    prerelease_part = None
    core_part = main_part
    
    # Find the first '-' that separates prerelease
    # But note: prerelease can contain '-', so we need to find where the core ends
    # The core is MAJOR.MINOR.PATCH, then optionally -PRERELEASE
    # We need to split on the first '-' after the third dot? Not quite.
    # Actually, the format is MAJOR.MINOR.PATCH[-PRERELEASE]
    # So we first validate that the core part before any potential prerelease has exactly 3 numeric parts separated by dots.
    
    # Let's find where the prerelease starts. It starts with '-' after MAJOR.MINOR.PATCH
    # We need to check if there's a '-' in main_part that could start prerelease.
    # But prerelease identifiers can have '-', so we can't just split on '-'.
    # Instead, let's try to match the pattern more carefully.
    
    # Strategy: Try to extract MAJOR.MINOR.PATCH from the beginning.
    # They are separated by dots. After three numbers, either end or '-' follows.
    
    # Find positions of dots
    dots = []
    pos = 0
    while True:
        idx = main_part.find('.', pos)
        if idx == -1:
            break
        dots.append(idx)
        pos = idx + 1
    
    # We need at least 2 dots for MAJOR.MINOR.PATCH
    if len(dots) < 2:
        return None
    
    # The first two dots separate MAJOR, MINOR, and the rest starts with PATCH
    # But PATCH might be followed by -PRERELEASE or end
    # Let's say MAJOR is up to first dot, MINOR between first and second dot
    # Then the remainder after second dot is PATCH[-PRERELEASE]
    
    major_str = main_part[:dots[0]]
    minor_str = main_part[dots[0]+1:dots[1]]
    remainder = main_part[dots[1]+1:]
    
    # Now from remainder, we need to extract PATCH and optional PRERELEASE
    # PATCH is numeric, then either end or '-' followed by prerelease
    
    # Find the first '-' in remainder that could separate PATCH from PRERELEASE
    # But PATCH itself doesn't have '-' (it's purely numeric)
    # So we look for '-' in remainder. The part before the first '-' is PATCH candidate.
    # However, what if there's no '-'? Then the whole remainder is PATCH.
    
    dash_idx = remainder.find('-')
    if dash_idx == -1:
        patch_str = remainder
        prerelease_str = None
    else:
        patch_str = remainder[:dash_idx]
        prerelease_str = remainder[dash_idx+1:]
    
    # Validate MAJOR, MINOR, PATCH
    if not is_valid_numeric_part(major_str):
        return None
    if not is_valid_numeric_part(minor_str):
        return None
    if not is_valid_numeric_part(patch_str):
        return None
    
    # Convert to int for comparison
    major = int(major_str)
    minor = int(minor_str)
    patch = int(patch_str)
    
    # Validate prerelease if present
    if prerelease_str is not None:
        if not prerelease_str:
            return None
        pre_ids = prerelease_str.split('.')
        for pid in pre_ids:
            if not is_valid_prerelease_identifier(pid):
                return None
    
    return (major, minor, patch, prerelease_str, line)

def compare_versions(v1, v2):
    """
    Compare two parsed versions. Each is (major, minor, patch, prerelease_str, original_line).
    Returns negative if v1 < v2, positive if v1 > v2, 0 if equal precedence.
    """
    m1, mi1, p1, pr1, _ = v1
    m2, mi2, p2, pr2, _ = v2
    
    # Compare major, minor, patch numerically
    if m1 != m2:
        return m1 - m2
    if mi1 != mi2:
        return mi1 - mi2
    if p1 != p2:
        return p1 - p2
    
    # If equal, compare prerelease
    # Version with prerelease is lower than without
    if pr1 is None and pr2 is None:
        return 0
    if pr1 is None:
        return 1  # v1 has no prerelease, v2 does -> v1 is higher
    if pr2 is None:
        return -1  # v1 has prerelease, v2 doesn't -> v1 is lower
    
    # Both have prerelease
    ids1 = pr1.split('.')
    ids2 = pr2.split('.')
    
    for i in range(min(len(ids1), len(ids2))):
        id1 = ids1[i]
        id2 = ids2[i]
        
        # Check if numeric
        num1 = id1.isdigit()
        num2 = id2.isdigit()
        
        if num1 and num2:
            n1 = int(id1)
            n2 = int(id2)
            if n1 != n2:
                return n1 - n2
        elif num1:
            # Numeric is lower than non-numeric
            return -1
        elif num2:
            return 1
        else:
            # Both non-numeric, compare ASCII
            if id1 < id2:
                return -1
            elif id1 > id2:
                return 1
        
        # Equal so far, continue
    
    # All shared identifiers equal, fewer identifiers is lower
    if len(ids1) < len(ids2):
        return -1
    elif len(ids1) > len(ids2):
        return 1
    else:
        return 0

def main():
    lines = sys.stdin.read().splitlines()
    
    valid_versions = []
    invalid_count = 0
    
    for line in lines:
        stripped = line.rstrip('\r\n')
        if stripped == '':
            continue
        
        parsed = parse_version(stripped)
        if parsed is None:
            invalid_count += 1
        else:
            valid_versions.append(parsed)
    
    # Sort using functools.cmp_to_key equivalent manually since we can't import functools easily? 
    # Actually we can use sorted with key if we make a comparable object, but easier to use cmp_to_key
    from functools import cmp_to_key
    
    def cmp_wrapper(a, b):
        return compare_versions(a, b)
    
    valid_versions.sort(key=cmp_to_key(cmp_wrapper))
    
    for v in valid_versions:
        print(v[4])
    
    print(f"invalid {invalid_count}")

if __name__ == '__main__':
    main()
