import sys
import re
from functools import cmp_to_key

def parse_version(line):
    # Must match exactly
    m = re.fullmatch(
        r'(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)'
        r'(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?'
        r'(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?',
        line
    )
    if not m:
        return None
    major, minor, patch = m.group(1), m.group(2), m.group(3)
    pre = m.group(4)
    build = m.group(5)
    
    pre_ids = None
    if pre is not None:
        pre_ids = pre.split('.')
        for ident in pre_ids:
            if ident.isdigit():
                if len(ident) > 1 and ident[0] == '0':
                    return None
    # build ids: just need to be non-empty runs of allowed chars, regex already ensures
    return (int(major), int(minor), int(patch), pre_ids)

def compare_pre(a, b):
    # both are list of identifiers, or None
    if a is None and b is None:
        return 0
    if a is None:
        return 1  # no prerelease > prerelease
    if b is None:
        return -1
    for x, y in zip(a, b):
        x_num = x.isdigit()
        y_num = y.isdigit()
        if x_num and y_num:
            xi, yi = int(x), int(y)
            if xi != yi:
                return -1 if xi < yi else 1
        elif x_num and not y_num:
            return -1
        elif not x_num and y_num:
            return 1
        else:
            if x != y:
                return -1 if x < y else 1
    if len(a) != len(b):
        return -1 if len(a) < len(b) else 1
    return 0

def compare_versions(va, vb):
    for i in range(3):
        if va[i] != vb[i]:
            return -1 if va[i] < vb[i] else 1
    return compare_pre(va[3], vb[3])

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    # Handle trailing newline: split creates trailing empty string, but empty lines skipped anyway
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
    
    # stable sort
    valid.sort(key=cmp_to_key(lambda a, b: compare_versions(a[1], b[1])))
    
    out = []
    for line, _ in valid:
        out.append(line)
    out.append('invalid %d' % invalid_count)
    sys.stdout.write('\n'.join(out) + '\n')

if __name__ == '__main__':
    main()
