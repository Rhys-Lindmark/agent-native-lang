import sys
import re
from functools import cmp_to_key

def parse_line(line):
    # Returns (major, minor, patch, prerelease_list_or_None, build_str_or_None) or None if invalid
    # Must match entire line exactly.
    # Pattern: MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
    # No spaces, no extra chars.
    if not line:
        return None
    # Quick check for spaces or empty
    if any(c.isspace() for c in line):
        return None
    
    # Split off build
    if '+' in line:
        # There must be exactly one '+'? Actually semver: build after '+', only one '+'
        # The format says [+BUILD]. BUILD identifiers can contain [0-9A-Za-z-], not '+'.
        # So exactly one '+'.
        if line.count('+') != 1:
            return None
        core, build = line.split('+', 1)
        if not build:
            return None
        # validate build
        for ident in build.split('.'):
            if not ident:
                return None
            for c in ident:
                if not (c.isdigit() or c.isalpha() or c == '-'):
                    return None
            # note: isalpha() includes unicode letters; we need ASCII only
            # so better check explicitly
        # re-validate with explicit ascii check
        for ident in build.split('.'):
            if not ident:
                return None
            for c in ident:
                if not (('0' <= c <= '9') or ('A' <= c <= 'Z') or ('a' <= c <= 'z') or c == '-'):
                    return None
    else:
        core = line
        build = None
    
    # Split off prerelease
    if '-' in core:
        # The first '-' separates version from prerelease
        # But MAJOR.MINOR.PATCH part cannot contain '-', so split at first '-'
        idx = core.find('-')
        version_part = core[:idx]
        prerelease = core[idx+1:]
        if not prerelease:
            return None
        # validate prerelease
        idents = prerelease.split('.')
        for ident in idents:
            if not ident:
                return None
            for c in ident:
                if not (('0' <= c <= '9') or ('A' <= c <= 'Z') or ('a' <= c <= 'z') or c == '-'):
                    return None
            # if all digits, no leading zero unless it's "0"
            if ident.isdigit():
                if len(ident) > 1 and ident[0] == '0':
                    return None
    else:
        version_part = core
        prerelease = None
    
    # Now version_part must be MAJOR.MINOR.PATCH
    parts = version_part.split('.')
    if len(parts) != 3:
        return None
    nums = []
    for p in parts:
        if not p:
            return None
        # must be digits only
        for c in p:
            if not ('0' <= c <= '9'):
                return None
        # no leading zero unless "0"
        if len(p) > 1 and p[0] == '0':
            return None
        nums.append(int(p))
    
    # prerelease list or None
    if prerelease is not None:
        pre_list = prerelease.split('.')
    else:
        pre_list = None
    
    return (nums[0], nums[1], nums[2], pre_list, build)


def compare_prerelease(a, b):
    # a, b are lists of identifiers (strings) or None
    # None means no prerelease (higher precedence)
    if a is None and b is None:
        return 0
    if a is None:
        return 1  # no prerelease > prerelease
    if b is None:
        return -1
    
    # compare identifier by identifier
    for x, y in zip(a, b):
        x_num = x.isdigit()
        y_num = y.isdigit()
        if x_num and y_num:
            xi = int(x)
            yi = int(y)
            if xi < yi:
                return -1
            if xi > yi:
                return 1
        elif x_num and not y_num:
            return -1
        elif not x_num and y_num:
            return 1
        else:
            # both non-numeric, ASCII order
            if x < y:
                return -1
            if x > y:
                return 1
    # all shared equal
    if len(a) < len(b):
        return -1
    if len(a) > len(b):
        return 1
    return 0


def compare_versions(v1, v2):
    # v1, v2 are tuples (major, minor, patch, pre_list, build)
    for i in range(3):
        if v1[i] < v2[i]:
            return -1
        if v1[i] > v2[i]:
            return 1
    return compare_prerelease(v1[3], v2[3])


def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    # Note: if input ends with newline, split gives trailing empty string
    # We skip empty lines, so that's fine.
    # But careful: lines could contain '\r'? We'll strip '\r' at end just in case?
    # The task says empty lines are skipped. We should not strip other whitespace.
    # But if input has Windows line endings, '\r' would be at end of line.
    # The task likely uses Unix. We'll handle '\r' by removing trailing '\r' only.
    # Actually, better: splitlines() handles both. But splitlines() also splits on other unicode line boundaries.
    # The spec says "each input line", probably '\n'. We'll use splitlines().
    pass

if __name__ == '__main__':
    # Use splitlines to handle \r\n gracefully
    data = sys.stdin.read()
    lines = data.splitlines()
    
    valid = []
    invalid_count = 0
    
    for line in lines:
        if line == '':
            continue
        parsed = parse_line(line)
        if parsed is None:
            invalid_count += 1
        else:
            valid.append((line, parsed))
    
    # Stable sort by precedence
    def cmp_items(a, b):
        return compare_versions(a[1], b[1])
    
    valid.sort(key=cmp_to_key(cmp_items))
    
    out = []
    for line, _ in valid:
        out.append(line)
    out.append(f"invalid {invalid_count}")
    
    sys.stdout.write('\n'.join(out) + '\n')
