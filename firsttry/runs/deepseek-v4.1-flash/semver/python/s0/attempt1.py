import sys
import re
from functools import cmp_to_key

def is_valid_identifier(s, is_prerelease):
    if not s:
        return False
    if not re.fullmatch(r'[0-9A-Za-z-]+', s):
        return False
    if is_prerelease and s.isdigit():
        if len(s) > 1 and s[0] == '0':
            return False
    return True

def parse_version(line):
    # MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
    m = re.fullmatch(r'(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+([0-9A-Za-z.-]+))?', line)
    if not m:
        return None
    major, minor, patch, pre, build = m.groups()
    # numeric parts: no leading zero unless "0"
    for num in (major, minor, patch):
        if len(num) > 1 and num[0] == '0':
            return None
        if len(num) > 30:
            return None
    # prerelease
    pre_ids = None
    if pre is not None:
        pre_ids = pre.split('.')
        for ident in pre_ids:
            if not is_valid_identifier(ident, True):
                return None
    # build
    if build is not None:
        build_ids = build.split('.')
        for ident in build_ids:
            if not is_valid_identifier(ident, False):
                return None
    return (int(major), int(minor), int(patch), pre_ids)

def compare_versions(a, b):
    # a, b are tuples (major, minor, patch, pre_ids)
    for i in range(3):
        if a[i] != b[i]:
            return -1 if a[i] < b[i] else 1
    pa, pb = a[3], b[3]
    if pa is None and pb is None:
        return 0
    if pa is None:
        return 1  # no prerelease is higher
    if pb is None:
        return -1
    # compare identifiers
    for ia, ib in zip(pa, pb):
        na = ia.isdigit()
        nb = ib.isdigit()
        if na and nb:
            # numeric compare; note leading zero already excluded, but compare by length then value
            if len(ia) != len(ib):
                return -1 if len(ia) < len(ib) else 1
            if ia != ib:
                return -1 if ia < ib else 1
        elif na and not nb:
            return -1
        elif not na and nb:
            return 1
        else:
            if ia != ib:
                return -1 if ia < ib else 1
    if len(pa) != len(pb):
        return -1 if len(pa) < len(pb) else 1
    return 0

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    valid = []
    invalid_count = 0
    for idx, line in enumerate(lines):
        if line == '':
            continue
        parsed = parse_version(line)
        if parsed is None:
            invalid_count += 1
        else:
            valid.append((parsed, idx, line))
    valid.sort(key=cmp_to_key(lambda x, y: compare_versions(x[0], y[0])))
    out = []
    for _, _, line in valid:
        out.append(line)
    out.append(f"invalid {invalid_count}")
    sys.stdout.write('\n'.join(out) + '\n')

if __name__ == '__main__':
    main()
