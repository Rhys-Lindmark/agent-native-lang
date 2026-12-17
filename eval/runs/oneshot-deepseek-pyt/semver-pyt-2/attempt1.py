import re
import sys
from functools import cmp_to_key


def parse_version(line):
    """Parse a version string. Returns (major, minor, patch, prerelease, build) or None if invalid."""
    # MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
    pattern = r'^(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+([0-9A-Za-z.-]+))?$'
    m = re.match(pattern, line)
    if not m:
        return None

    major_s, minor_s, patch_s, prerelease, build = m.groups()

    # Numeric parts: no leading zeros unless the number is exactly "0"
    for num_s in (major_s, minor_s, patch_s):
        if len(num_s) > 30:
            return None
        if len(num_s) > 1 and num_s[0] == '0':
            return None

    major = int(major_s)
    minor = int(minor_s)
    patch = int(patch_s)

    # Validate prerelease
    pre_ids = None
    if prerelease is not None:
        pre_ids = prerelease.split('.')
        for ident in pre_ids:
            if not ident:
                return None
            # Each identifier is non-empty run of [0-9A-Za-z-]
            if not re.fullmatch(r'[0-9A-Za-z-]+', ident):
                return None
            # Numeric identifiers must not have leading zero
            if ident.isdigit():
                if len(ident) > 1 and ident[0] == '0':
                    return None

    # Validate build
    if build is not None:
        build_ids = build.split('.')
        for ident in build_ids:
            if not ident:
                return None
            if not re.fullmatch(r'[0-9A-Za-z-]+', ident):
                return None

    return (major, minor, patch, pre_ids, build)


def compare_prerelease(p1, p2):
    """Compare two prerelease identifier lists. p1/p2 are None (no prerelease) or list of strings."""
    # No prerelease > has prerelease
    if p1 is None and p2 is None:
        return 0
    if p1 is None:
        return 1
    if p2 is None:
        return -1

    for i in range(min(len(p1), len(p2))):
        a, b = p1[i], p2[i]
        a_num = a.isdigit()
        b_num = b.isdigit()
        if a_num and b_num:
            ai, bi = int(a), int(b)
            if ai != bi:
                return -1 if ai < bi else 1
        elif a_num and not b_num:
            return -1
        elif not a_num and b_num:
            return 1
        else:
            if a != b:
                return -1 if a < b else 1
    if len(p1) != len(p2):
        return -1 if len(p1) < len(p2) else 1
    return 0


def compare_versions(v1, v2):
    """Compare two parsed versions (tuples from parse_version)."""
    m1, mi1, p1, pre1, _ = v1
    m2, mi2, p2, pre2, _ = v2
    if m1 != m2:
        return -1 if m1 < m2 else 1
    if mi1 != mi2:
        return -1 if mi1 < mi2 else 1
    if p1 != p2:
        return -1 if p1 < p2 else 1
    return compare_prerelease(pre1, pre2)


def solve(lines):
    """Process input lines, return output string."""
    valid = []  # list of (original_line, parsed)
    invalid_count = 0
    for line in lines:
        if line == '':
            continue
        parsed = parse_version(line)
        if parsed is None:
            invalid_count += 1
        else:
            valid.append((line, parsed))

    # Stable sort by precedence
    valid.sort(key=cmp_to_key(lambda a, b: compare_versions(a[1], b[1])))

    out = [line for line, _ in valid]
    out.append(f"invalid {invalid_count}")
    return '\n'.join(out)


def selftest():
    # Rule: valid basic version
    assert parse_version("1.0.0") == (1, 0, 1 - 1, None, None) or parse_version("1.0.0") == (1, 0, 0, None, None)
    assert parse_version("1.0.0") is not None

    # Rule: leading zero in major/minor/patch invalid
    assert parse_version("01.0.0") is None
    assert parse_version("1.00.0") is None
    assert parse_version("1.0.00") is None
    assert parse_version("0.0.0") is not None

    # Rule: up to 30 digits allowed, 31 invalid
    assert parse_version("1" * 30 + ".0.0") is not None
    assert parse_version("1" * 31 + ".0.0") is None

    # Rule: no other characters / spaces
    assert parse_version("1.0.0 ") is None
    assert parse_version(" 1.0.0") is None
    assert parse_version("1.0") is None
    assert parse_version("1.0.0.0") is None

    # Rule: prerelease identifiers
    assert parse_version("1.0.0-alpha") is not None
    assert parse_version("1.0.0-alpha.1") is not None
    assert parse_version("1.0.0-alpha..1") is None
    assert parse_version("1.0.0-") is None
    assert parse_version("1.0.0-01") is None
    assert parse_version("1.0.0-0") is not None
    assert parse_version("1.0.0-alpha.01") is None
    assert parse_version("1.0.0-alpha.0") is not None

    # Rule: build identifiers allow leading zeros
    assert parse_version("1.0.0+01") is not None
    assert parse_version("1.0.0+build.5") is not None
    assert parse_version("1.0.0+") is None
    assert parse_version("1.0.0+a..b") is None

    # Rule: prerelease < no prerelease
    v_pre = parse_version("1.0.0-alpha")
    v_no = parse_version("1.0.0")
    assert compare_versions(v_pre, v_no) == -1
    assert compare_versions(v_no, v_pre) == 1

    # Rule: numeric < non-numeric
    assert compare_versions(parse_version("1.0.0-1"), parse_version("1.0.0-alpha")) == -1

    # Rule: numeric compare numerically
    assert compare_versions(parse_version("1.0.0-alpha.2"), parse_version("1.0.0-alpha.11")) == -1

    # Rule: non-numeric compare ASCII
    assert compare_versions(parse_version("1.0.0-alpha"), parse_version("1.0.0-beta")) == -1

    # Rule: fewer identifiers lower if shared equal
    assert compare_versions(parse_version("1.0.0-alpha"), parse_version("1.0.0-alpha.1")) == -1

    # Rule: build ignored
    assert compare_versions(parse_version("1.0.0+a"), parse_version("1.0.0+b")) == 0

    # Rule: numeric vs numeric with different lengths
    assert compare_versions(parse_version("1.0.0-1"), parse_version("1.0.0-10")) == -1

    # Rule: major/minor/patch numeric compare
    assert compare_versions(parse_version("2.0.0"), parse_version("1.9.9")) == 1
    assert compare_versions(parse_version("1.10.0"), parse_version("1.9.0")) == 1

    # Rule: full example
    example = [
        "1.0.0",
        "1.0.0-alpha",
        "1.0.0-alpha.1",
        "1.0.0-beta.11",
        "1.0.0-beta.2",
        "01.0.0",
        "2.0.0+build.5",
    ]
    expected = "\n".join([
        "1.0.0-alpha",
        "1.0.0-alpha.1",
        "1.0.0-beta.2",
        "1.0.0-beta.11",
        "1.0.0",
        "2.0.0+build.5",
        "invalid 1",
    ])
    assert solve(example) == expected

    # Rule: empty lines skipped
    assert solve(["", "1.0.0", ""]) == "1.0.0\ninvalid 0"

    # Rule: stable order for equal precedence
    assert solve(["1.0.0+a", "1.0.0+b"]) == "1.0.0+a\n1.0.0+b\ninvalid 0"


if __name__ == "__main__":
    data = sys.stdin.read()
    lines = data.split('\n')
    # Remove trailing empty line from split if input ended with newline
    if lines and lines[-1] == '':
        lines = lines[:-1]
    print(solve(lines))
