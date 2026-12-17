import sys
import re
from functools import cmp_to_key

def parse_version(line):
    # Regex for the whole version
    m = re.fullmatch(
        r'(0|[1-9][0-9]{0,29})\.(0|[1-9][0-9]{0,29})\.(0|[1-9][0-9]{0,29})'
        r'(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?'
        r'(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?',
        line
    )
    if not m:
        return None
    major, minor, patch, pre, build = m.groups()
    # Validate prerelease identifiers
    pre_ids = None
    if pre is not None:
        pre_ids = pre.split('.')
        for ident in pre_ids:
            if not ident:
                return None
            if ident.isdigit() and len(ident) > 1 and ident[0] == '0':
                return None
    # Validate build identifiers
    if build is not None:
        for ident in build.split('.'):
            if not ident:
                return None
    return (int(major), int(minor), int(patch), pre_ids)

def compare_pre(a, b):
    # a and b are lists of identifiers or None
    if a is None and b is None:
        return 0
    if a is None:
        return 1  # no prerelease > prerelease
    if b is None:
        return -1
    i = 0
    while i < len(a) and i < len(b):
        x, y = a[i], b[i]
        x_num = x.isdigit()
        y_num = y.isdigit()
        if x_num and y_num:
            xi, yi = int(x), int(y)
            if xi < yi:
                return -1
            if xi > yi:
                return 1
        elif x_num and not y_num:
            return -1
        elif not x_num and y_num:
            return 1
        else:
            if x < y:
                return -1
            if x > y:
                return 1
        i += 1
    if len(a) < len(b):
        return -1
    if len(a) > len(b):
        return 1
    return 0

def compare_versions(v1, v2):
    # v1, v2 are parsed tuples
    for i in range(3):
        if v1[i] < v2[i]:
            return -1
        if v1[i] > v2[i]:
            return 1
    return compare_pre(v1[3], v2[3])

def main():
    data = sys.stdin.read().splitlines()
    valid = []
    invalid_count = 0
    for line in data:
        if line == '':
            continue
        parsed = parse_version(line)
        if parsed is None:
            invalid_count += 1
        else:
            valid.append((parsed, line))
    valid.sort(key=cmp_to_key(lambda a, b: compare_versions(a[0], b[0])))
    out = []
    for _, line in valid:
        out.append(line)
    out.append(f"invalid {invalid_count}")
    sys.stdout.write("\n".join(out) + "\n")

if __name__ == "__main__":
    main()
