import sys
import re

def parse_version(line):
    # Full regex for MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
    m = re.fullmatch(
        r'(0|[1-9][0-9]{0,29})\.(0|[1-9][0-9]{0,29})\.(0|[1-9][0-9]{0,29})'
        r'(?:-((?:[0-9A-Za-z-]+)(?:\.(?:[0-9A-Za-z-]+))*))?'
        r'(?:\+((?:[0-9A-Za-z-]+)(?:\.(?:[0-9A-Za-z-]+))*))?',
        line
    )
    if not m:
        return None
    major, minor, patch, pre, build = m.groups()
    # Validate prerelease identifiers: numeric-only must not have leading zero
    if pre is not None:
        for ident in pre.split('.'):
            if ident.isdigit() and len(ident) > 1 and ident[0] == '0':
                return None
    return (int(major), int(minor), int(patch), pre)

def compare_prerelease(a, b):
    # a, b are prerelease strings or None
    # None (no prerelease) is HIGHER than any prerelease
    if a is None and b is None:
        return 0
    if a is None:
        return 1  # a higher
    if b is None:
        return -1  # b higher
    ai = a.split('.')
    bi = b.split('.')
    for x, y in zip(ai, bi):
        xn = x.isdigit()
        yn = y.isdigit()
        if xn and yn:
            xi, yi = int(x), int(y)
            if xi != yi:
                return -1 if xi < yi else 1
        elif xn and not yn:
            return -1  # numeric lower
        elif yn and not xn:
            return 1
        else:
            if x != y:
                return -1 if x < y else 1
    if len(ai) != len(bi):
        return -1 if len(ai) < len(bi) else 1
    return 0

def cmp_versions(v1, v2):
    for i in range(3):
        if v1[i] != v2[i]:
            return -1 if v1[i] < v2[i] else 1
    return compare_prerelease(v1[3], v2[3])

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    # If input ends with newline, last element is empty; that's fine, it's skipped
    valid = []
    invalid = 0
    for line in lines:
        if line == '':
            continue
        parsed = parse_version(line)
        if parsed is None:
            invalid += 1
        else:
            valid.append((line, parsed))

    # Stable sort by precedence
    import functools
    valid.sort(key=functools.cmp_to_key(lambda a, b: cmp_versions(a[1], b[1])))

    out = []
    for line, _ in valid:
        out.append(line)
    out.append('invalid %d' % invalid)
    sys.stdout.write('\n'.join(out) + '\n')

if __name__ == '__main__':
    main()
