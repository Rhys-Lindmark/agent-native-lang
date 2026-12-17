import sys
import re
from functools import cmp_to_key

def parse_version(line):
    # Returns (major, minor, patch, prerelease_list_or_None, build_list_or_None) or None if invalid
    # Regex for full match
    pattern = re.compile(
        r'^(0|[1-9][0-9]{0,29})\.(0|[1-9][0-9]{0,29})\.(0|[1-9][0-9]{0,29})'
        r'(?:-('
            r'(?:0|[1-9][0-9]*|[0-9A-Za-z-]*[A-Za-z-][0-9A-Za-z-]*)'
            r'(?:\.(?:0|[1-9][0-9]*|[0-9A-Za-z-]*[A-Za-z-][0-9A-Za-z-]*))*'
        r'))?'
        r'(?:\+('
            r'[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*'
        r'))?$'
    )
    m = pattern.fullmatch(line)
    if not m:
        return None
    major = int(m.group(1))
    minor = int(m.group(2))
    patch = int(m.group(3))
    pre_str = m.group(4)
    build_str = m.group(5)
    prerelease = pre_str.split('.') if pre_str is not None else None
    build = build_str.split('.') if build_str is not None else None
    return (major, minor, patch, prerelease, build)

def compare_identifiers(a, b):
    # a, b are strings; numeric compare if both numeric, else ASCII
    a_num = a.isdigit()
    b_num = b.isdigit()
    if a_num and b_num:
        # Compare numerically; no leading zeros allowed so length works but int safer
        ai = int(a)
        bi = int(b)
        if ai < bi:
            return -1
        elif ai > bi:
            return 1
        else:
            return 0
    elif a_num and not b_num:
        return -1
    elif not a_num and b_num:
        return 1
    else:
        if a < b:
            return -1
        elif a > b:
            return 1
        else:
            return 0

def compare_versions(v1, v2):
    # v1, v2 are parsed tuples
    m1, mi1, p1, pre1, _ = v1
    m2, mi2, p2, pre2, _ = v2
    if m1 != m2:
        return -1 if m1 < m2 else 1
    if mi1 != mi2:
        return -1 if mi1 < mi2 else 1
    if p1 != p2:
        return -1 if p1 < p2 else 1
    # prerelease
    if pre1 is None and pre2 is None:
        return 0
    if pre1 is None:
        return 1  # no prerelease > prerelease
    if pre2 is None:
        return -1
    # both have prerelease
    for i in range(min(len(pre1), len(pre2))):
        c = compare_identifiers(pre1[i], pre2[i])
        if c != 0:
            return c
    if len(pre1) < len(pre2):
        return -1
    elif len(pre1) > len(pre2):
        return 1
    else:
        return 0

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
    # stable sort
    valid.sort(key=cmp_to_key(lambda a, b: compare_versions(a[1], b[1])))
    out = []
    for line, _ in valid:
        out.append(line)
    out.append(f"invalid {invalid_count}")
    sys.stdout.write("\n".join(out) + "\n")

if __name__ == "__main__":
    main()
