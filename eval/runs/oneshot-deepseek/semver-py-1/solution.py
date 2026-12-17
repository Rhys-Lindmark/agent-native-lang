import sys
import re
from functools import cmp_to_key

NUM_RE = re.compile(r'^(0|[1-9][0-9]*)$')
IDENT_RE = re.compile(r'^[0-9A-Za-z-]+$')
VERSION_RE = re.compile(
    r'^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)'
    r'(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?'
    r'(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$'
)

def parse(line):
    m = VERSION_RE.match(line)
    if not m:
        return None
    major, minor, patch, pre, build = m.groups()
    if pre is not None:
        for ident in pre.split('.'):
            if not ident:
                return None
            if ident.isdigit():
                if not NUM_RE.match(ident):
                    return None
    if build is not None:
        for ident in build.split('.'):
            if not ident or not IDENT_RE.match(ident):
                return None
    pre_list = pre.split('.') if pre is not None else None
    return (int(major), int(minor), int(patch), pre_list)

def cmp_pre_id(a, b):
    a_num = a.isdigit()
    b_num = b.isdigit()
    if a_num and b_num:
        ai, bi = int(a), int(b)
        return (ai > bi) - (ai < bi)
    if a_num and not b_num:
        return -1
    if not a_num and b_num:
        return 1
    return (a > b) - (a < b)

def cmp_versions(x, y):
    # x, y are (version_tuple, index)
    vx, vy = x[0], y[0]
    for i in range(3):
        if vx[i] != vy[i]:
            return (vx[i] > vy[i]) - (vx[i] < vy[i])
    px, py = vx[3], vy[3]
    if px is None and py is None:
        return 0
    if px is None:
        return 1
    if py is None:
        return -1
    for a, b in zip(px, py):
        c = cmp_pre_id(a, b)
        if c != 0:
            return c
    return (len(px) > len(py)) - (len(px) < len(py))

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    # Handle trailing newline: split produces a trailing empty string; that's fine,
    # empty lines are skipped anyway.
    valid = []
    invalid = 0
    for idx, line in enumerate(lines):
        if line == '':
            continue
        # Strip potential trailing '\r' for Windows line endings
        if line.endswith('\r'):
            line = line[:-1]
            if line == '':
                continue
        v = parse(line)
        if v is None:
            invalid += 1
        else:
            valid.append((v, idx, line))
    valid.sort(key=cmp_to_key(lambda a, b: cmp_versions((a[0], a[1]), (b[0], b[1]))))
    out = []
    for v, idx, line in valid:
        out.append(line)
    out.append('invalid %d' % invalid)
    sys.stdout.write('\n'.join(out) + '\n')

if __name__ == '__main__':
    main()
