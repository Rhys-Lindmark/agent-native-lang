import sys
import re
from functools import cmp_to_key


VERSION_RE = re.compile(
    r'^(0|[1-9][0-9]{0,29})\.(0|[1-9][0-9]{0,29})\.(0|[1-9][0-9]{0,29})'
    r'(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?'
    r'(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$'
)

IDENT_RE = re.compile(r'^[0-9A-Za-z-]+$')
NUMERIC_RE = re.compile(r'^[0-9]+$')


def parse_version(line):
    """Return a tuple (major, minor, patch, prerelease_list_or_None, build) or None if invalid."""
    m = VERSION_RE.match(line)
    if not m:
        return None
    major_s, minor_s, patch_s, pre_s, build_s = m.groups()

    # Numeric identifiers in prerelease must not have leading zeros.
    pre_list = None
    if pre_s is not None:
        parts = pre_s.split('.')
        for p in parts:
            if not IDENT_RE.match(p):
                return None
            if NUMERIC_RE.match(p):
                if len(p) > 1 and p[0] == '0':
                    return None
        pre_list = parts

    build_list = None
    if build_s is not None:
        parts = build_s.split('.')
        for p in parts:
            if not IDENT_RE.match(p):
                return None
        build_list = parts

    return (int(major_s), int(minor_s), int(patch_s), pre_list, build_list)


def compare_prerelease(a, b):
    """Compare two prerelease lists (both non-None). Return -1, 0, 1."""
    i = 0
    while i < len(a) and i < len(b):
        ia, ib = a[i], b[i]
        a_num = NUMERIC_RE.match(ia) is not None
        b_num = NUMERIC_RE.match(ib) is not None
        if a_num and b_num:
            va, vb = int(ia), int(ib)
            if va < vb:
                return -1
            if va > vb:
                return 1
        elif a_num and not b_num:
            return -1
        elif not a_num and b_num:
            return 1
        else:
            if ia < ib:
                return -1
            if ia > ib:
                return 1
        i += 1
    if len(a) < len(b):
        return -1
    if len(a) > len(b):
        return 1
    return 0


def compare_versions(v1, v2):
    """Compare two parsed version tuples. Return -1, 0, 1."""
    for i in range(3):
        if v1[i] < v2[i]:
            return -1
        if v1[i] > v2[i]:
            return 1
    p1, p2 = v1[3], v2[3]
    if p1 is None and p2 is None:
        return 0
    if p1 is None:
        return 1  # no prerelease is higher
    if p2 is None:
        return -1
    return compare_prerelease(p1, p2)


def solve(lines):
    valid = []  # list of (original_index, line, parsed)
    invalid_count = 0
    for idx, line in enumerate(lines):
        if line == '':
            continue
        parsed = parse_version(line)
        if parsed is None:
            invalid_count += 1
        else:
            valid.append((idx, line, parsed))

    def cmp(a, b):
        c = compare_versions(a[2], b[2])
        if c != 0:
            return c
        return a[0] - b[0]

    valid.sort(key=cmp_to_key(cmp))
    out = [v[1] for v in valid]
    out.append("invalid %d" % invalid_count)
    return "\n".join(out)


def selftest():
    # Valid basics
    assert parse_version("1.0.0") == (1, 0, 0, None, None)
    assert parse_version("0.0.0") == (0, 0, 0, None, None)
    assert parse_version("1.0.0-alpha") == (1, 0, 0, ["alpha"], None)
    assert parse_version("1.0.0-alpha.1") == (1, 0, 0, ["alpha", "1"], None)
    assert parse_version("2.0.0+build.5") == (2, 0, 0, None, ["build", "5"])
    assert parse_version("1.0.0-alpha+build") == (1, 0, 0, ["alpha"], ["build"])
    assert parse_version("1.0.0-0") == (1, 0, 0, ["0"], None)
    assert parse_version("1.0.0-x-y-z.0") == (1, 0, 0, ["x-y-z", "0"], None)
    assert parse_version("1.0.0+build-01") == (1, 0, 0, None, ["build-01"])

    # Invalid: leading zeros in numeric parts
    assert parse_version("01.0.0") is None
    assert parse_version("1.01.0") is None
    assert parse_version("1.0.00") is None

    # Invalid: prerelease numeric leading zero
    assert parse_version("1.0.0-01") is None
    assert parse_version("1.0.0-alpha.01") is None
    # Build allows leading zeros
    assert parse_version("1.0.0+01") == (1, 0, 0, None, ["01"])

    # Invalid: empty identifiers, spaces, extra chars
    assert parse_version("1.0.0-") is None
    assert parse_version("1.0.0+") is None
    assert parse_version("1.0.0-alpha.") is None
    assert parse_version("1.0.0-.alpha") is None
    assert parse_version("1.0.0-a..b") is None
    assert parse_version(" 1.0.0") is None
    assert parse_version("1.0.0 ") is None
    assert parse_version("1.0.0-alpha!") is None
    assert parse_version("1.0") is None
    assert parse_version("1.0.0.0") is None
    assert parse_version("v1.0.0") is None

    # 30 digit limit
    assert parse_version("1" * 30 + ".0.0") is not None
    assert parse_version("1" * 31 + ".0.0") is None

    # Precedence comparisons
    def cmp(a, b):
        return compare_versions(parse_version(a), parse_version(b))

    assert cmp("1.0.0", "1.0.0") == 0
    assert cmp("1.0.0", "2.0.0") == -1
    assert cmp("1.2.0", "1.10.0") == -1
    assert cmp("1.0.0-alpha", "1.0.0") == -1
    assert cmp("1.0.0", "1.0.0-alpha") == 1
    assert cmp("1.0.0-alpha", "1.0.0-alpha.1") == -1
    assert cmp("1.0.0-alpha.1", "1.0.0-alpha.beta") == -1
    assert cmp("1.0.0-alpha.beta", "1.0.0-beta") == -1
    assert cmp("1.0.0-beta.2", "1.0.0-beta.11") == -1
    assert cmp("1.0.0-beta.11", "1.0.0-rc.1") == -1
    assert cmp("1.0.0-rc.1", "1.0.0") == -1
    assert cmp("1.0.0-1", "1.0.0-alpha") == -1
    assert cmp("1.0.0-alpha", "1.0.0-1") == 1
    assert cmp("1.0.0-a", "1.0.0-b") == -1
    assert cmp("1.0.0-0", "1.0.0-0") == 0
    # Build ignored
    assert cmp("1.0.0+a", "1.0.0+b") == 0
    assert cmp("1.0.0-alpha+a", "1.0.0-alpha") == 0
    # Numeric vs non-numeric
    assert cmp("1.0.0-1", "1.0.0-a") == -1
    assert cmp("1.0.0-a", "1.0.0-1") == 1
    # Fewer identifiers lower
    assert cmp("1.0.0-a", "1.0.0-a.0") == -1

    # Full solve example
    sample = [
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
    assert solve(sample) == expected

    # Stable order for equal precedence
    assert solve(["1.0.0+b", "1.0.0+a", "1.0.0"]) == "1.0.0+b\n1.0.0+a\n1.0.0\ninvalid 0"

    # Empty lines skipped
    assert solve(["", "1.0.0", "", "bad", ""]) == "1.0.0\ninvalid 1"


def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    # Remove trailing empty line caused by final newline, but keep internal empties
    if lines and lines[-1] == '':
        lines = lines[:-1]
    sys.stdout.write(solve(lines))


if __name__ == "__main__":
    main()
