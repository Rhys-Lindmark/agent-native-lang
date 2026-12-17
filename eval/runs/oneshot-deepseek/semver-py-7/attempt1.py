import sys
import re

def parse_version(line):
    # MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
    m = re.fullmatch(
        r'([0-9]+)\.([0-9]+)\.([0-9]+)(?:-([0-9A-Za-z.-]+))?(?:\+([0-9A-Za-z.-]+))?',
        line
    )
    if not m:
        return None
    major_s, minor_s, patch_s, pre, build = m.groups()
    # No leading zeros for numbers (unless "0")
    for num in (major_s, minor_s, patch_s):
        if len(num) > 1 and num[0] == '0':
            return None
        if len(num) > 30:
            return None
    pre_ids = None
    if pre is not None:
        pre_ids = pre.split('.')
        for ident in pre_ids:
            if not ident:
                return None
            if not re.fullmatch(r'[0-9A-Za-z-]+', ident):
                return None
            if ident.isdigit():
                if len(ident) > 1 and ident[0] == '0':
                    return None
    if build is not None:
        build_ids = build.split('.')
        for ident in build_ids:
            if not ident:
                return None
            if not re.fullmatch(r'[0-9A-Za-z-]+', ident):
                return None
    return (int(major_s), int(minor_s), int(patch_s), pre_ids)

def compare_pre(a, b):
    # a, b are lists or None
    # None means no prerelease -> higher precedence
    if a is None and b is None:
        return 0
    if a is None:
        return 1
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
        elif yd and not xd:
            return 1
        else:
            if x != y:
                return -1 if x < y else 1
    if len(a) != len(b):
        return -1 if len(a) < len(b) else 1
    return 0

def compare_versions(v1, v2):
    m1, n1, p1, pre1 = v1
    m2, n2, p2, pre2 = v2
    if m1 != m2:
        return -1 if m1 < m2 else 1
    if n1 != n2:
        return -1 if n1 < n2 else 1
    if p1 != p2:
        return -1 if p1 < p2 else 1
    return compare_pre(pre1, pre2)

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    # Remove trailing empty string from final newline
    if lines and lines[-1] == '':
        lines.pop()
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
    # stable sort
    import functools
    def cmp(a, b):
        c = compare_versions(a[0], b[0])
        if c != 0:
            return c
        return a[1] - b[1]
    valid.sort(key=functools.cmp_to_key(cmp))
    out = []
    for _, _, line in valid:
        out.append(line)
    out.append(f"invalid {invalid_count}")
    sys.stdout.write('\n'.join(out) + '\n')

if __name__ == '__main__':
    main()
