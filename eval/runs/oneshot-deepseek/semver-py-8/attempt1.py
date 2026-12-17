import sys
import re

def parse_version(line):
    # Pattern for the full version string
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
            if ident == '':
                return None
            if not re.fullmatch(r'[0-9A-Za-z-]+', ident):
                return None
            if ident.isdigit() and len(ident) > 1 and ident[0] == '0':
                return None
    # Build identifiers already validated by regex ([0-9A-Za-z-]+ with dots)
    return (int(major), int(minor), int(patch), pre_ids)

def cmp_prerelease(a_ids, b_ids):
    # a_ids, b_ids: None if no prerelease, else list of identifiers
    if a_ids is None and b_ids is None:
        return 0
    if a_ids is None:
        return 1  # no prerelease > prerelease
    if b_ids is None:
        return -1
    i = 0
    while i < len(a_ids) and i < len(b_ids):
        a = a_ids[i]
        b = b_ids[i]
        a_num = a.isdigit()
        b_num = b.isdigit()
        if a_num and b_num:
            if len(a) != len(b):
                # numeric compare by length then lexicographic (no leading zeros so fine)
                if len(a) < len(b):
                    return -1
                elif len(a) > len(b):
                    return 1
            if a < b:
                return -1
            elif a > b:
                return 1
        elif a_num and not b_num:
            return -1
        elif not a_num and b_num:
            return 1
        else:
            if a < b:
                return -1
            elif a > b:
                return 1
        i += 1
    if len(a_ids) < len(b_ids):
        return -1
    elif len(a_ids) > len(b_ids):
        return 1
    return 0

def compare_versions(v1, v2):
    # v1, v2 are tuples (major, minor, patch, pre_ids)
    for i in range(3):
        if v1[i] < v2[i]:
            return -1
        elif v1[i] > v2[i]:
            return 1
    return cmp_prerelease(v1[3], v2[3])

def main():
    lines = sys.stdin.read().splitlines()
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
    # stable sort using functools.cmp_to_key
    from functools import cmp_to_key
    def cmp_items(a, b):
        return compare_versions(a[1], b[1])
    valid.sort(key=cmp_to_key(cmp_items))
    out = []
    for line, _ in valid:
        out.append(line)
    out.append(f"invalid {invalid_count}")
    sys.stdout.write('\n'.join(out) + '\n')

if __name__ == '__main__':
    main()
