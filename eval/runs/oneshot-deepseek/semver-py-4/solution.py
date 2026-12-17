import sys
import re
from functools import cmp_to_key

def parse_version(line):
    # MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
    # Build regex: numeric parts, optional prerelease, optional build
    m = re.fullmatch(
        r'(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z\-]+(?:\.[0-9A-Za-z\-]+)*))?(?:\+([0-9A-Za-z\-]+(?:\.[0-9A-Za-z\-]+)*))?',
        line
    )
    if not m:
        return None
    major_s, minor_s, patch_s, pre, build = m.groups()
    # Check no leading zeros
    for s in (major_s, minor_s, patch_s):
        if len(s) > 1 and s[0] == '0':
            return None
    pre_ids = None
    if pre is not None:
        pre_ids = pre.split('.')
        for pid in pre_ids:
            if pid == '':
                return None
            if pid.isdigit():
                if len(pid) > 1 and pid[0] == '0':
                    return None
    return (int(major_s), int(minor_s), int(patch_s), pre_ids)

def compare_prerelease(a, b):
    # a, b are lists of identifiers or None (None means no prerelease, higher)
    if a is None and b is None:
        return 0
    if a is None:
        return 1  # no prerelease is higher
    if b is None:
        return -1
    for x, y in zip(a, b):
        xd = x.isdigit()
        yd = y.isdigit()
        if xd and yd:
            xi, yi = int(x), int(y)
            if xi != yi:
                return -1 if xi < yi else 1
        elif xd and not yd:
            return -1
        elif not xd and yd:
            return 1
        else:
            if x != y:
                return -1 if x < y else 1
    if len(a) != len(b):
        return -1 if len(a) < len(b) else 1
    return 0

def cmp_versions(v1, v2):
    a = v1[1]
    b = v2[1]
    for i in range(3):
        if a[i] != b[i]:
            return -1 if a[i] < b[i] else 1
    return compare_prerelease(a[3], b[3])

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    valid = []
    invalid_count = 0
    for line in lines:
        if line == '':
            continue
        parsed = parse_version(line)
        if parsed is None:
            invalid_count += 1
        else:
            valid.append((line, parsed))
    # stable sort by precedence
    valid.sort(key=cmp_to_key(cmp_versions))
    out = []
    for line, _ in valid:
        out.append(line)
    out.append(f'invalid {invalid_count}')
    sys.stdout.write('\n'.join(out) + '\n')

if __name__ == '__main__':
    main()
