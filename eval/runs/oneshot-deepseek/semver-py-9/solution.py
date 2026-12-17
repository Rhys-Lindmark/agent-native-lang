import sys
import re
from functools import cmp_to_key

NUM_RE = re.compile(r'^(0|[1-9][0-9]*)$')
IDENT_RE = re.compile(r'^[0-9A-Za-z-]+$')

def parse_version(line):
    build = None
    prerelease = None
    core_part = line
    plus_idx = line.find('+')
    if plus_idx != -1:
        if line.find('+', plus_idx + 1) != -1:
            return None
        core_part = line[:plus_idx]
        build = line[plus_idx+1:]
        if not build:
            return None
        for ident in build.split('.'):
            if not ident or not IDENT_RE.match(ident):
                return None
    dash_idx = core_part.find('-')
    if dash_idx != -1:
        main = core_part[:dash_idx]
        prerelease_str = core_part[dash_idx+1:]
        if not prerelease_str:
            return None
        prerelease = prerelease_str.split('.')
        for ident in prerelease:
            if not ident or not IDENT_RE.match(ident):
                return None
            if ident.isdigit() and len(ident) > 1 and ident[0] == '0':
                return None
    else:
        main = core_part

    parts = main.split('.')
    if len(parts) != 3:
        return None
    for p in parts:
        if not NUM_RE.match(p):
            return None
    major, minor, patch = int(parts[0]), int(parts[1]), int(parts[2])
    return (major, minor, patch, prerelease)

def compare_prerelease(a, b):
    if a is None and b is None:
        return 0
    if a is None:
        return 1
    if b is None:
        return -1
    for i in range(min(len(a), len(b))):
        x, y = a[i], b[i]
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

def compare_versions(v1, v2):
    for i in range(3):
        if v1[i] != v2[i]:
            return -1 if v1[i] < v2[i] else 1
    return compare_prerelease(v1[3], v2[3])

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
    valid.sort(key=cmp_to_key(lambda a, b: compare_versions(a[1], b[1])))
    out = [line for line, _ in valid]
    out.append(f"invalid {invalid_count}")
    sys.stdout.write('\n'.join(out) + '\n')

if __name__ == '__main__':
    main()
