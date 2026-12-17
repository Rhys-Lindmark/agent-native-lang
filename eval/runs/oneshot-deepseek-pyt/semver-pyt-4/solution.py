import re
import sys

# Regex for semantic version
# MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
# MAJOR/MINOR/PATCH: 0 or [1-9][0-9]{0,29}
# PRERELEASE: identifiers sep by '.', each [0-9A-Za-z-]+ ; numeric-only must not have leading zero (0 ok)
# BUILD: identifiers sep by '.', each [0-9A-Za-z-]+
_IDENT = r"[0-9A-Za-z-]+"
_NUM_IDENT = r"(?:0|[1-9][0-9]*)"
_PRERELEASE = r"(?:{num}|{ident})(?:\.(?:{num}|{ident}))*".format(
    num=_NUM_IDENT, ident=r"[0-9A-Za-z-]*[A-Za-z-][0-9A-Za-z-]*"
)
# Actually easier: prerelease ident is [0-9A-Za-z-]+, but if all digits no leading zero.
# We'll validate identifiers separately in code rather than a monstrous regex.

_MAIN = r"(0|[1-9][0-9]{0,29})\.(0|[1-9][0-9]{0,29})\.(0|[1-9][0-9]{0,29})"
_SV_RE = re.compile(r"^" + _MAIN + r"(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$")


def _valid_ident(s: str, allow_leading_zero: bool) -> bool:
    if not s:
        return False
    for ch in s:
        if not (ch.isdigit() or ('A' <= ch <= 'Z') or ('a' <= ch <= 'z') or ch == '-'):
            return False
    if not allow_leading_zero:
        if s.isdigit() and len(s) > 1 and s[0] == '0':
            return False
    return True


def parse_version(line: str):
    """Return (major, minor, patch, prerelease_list_or_None, build_list_or_None) or None if invalid."""
    m = _SV_RE.match(line)
    if not m:
        return None
    major_s, minor_s, patch_s, pre_s, build_s = m.groups()
    major = int(major_s)
    minor = int(minor_s)
    patch = int(patch_s)
    pre = None
    if pre_s is not None:
        pre = pre_s.split('.')
        for ident in pre:
            if not _valid_ident(ident, allow_leading_zero=False):
                return None
    build = None
    if build_s is not None:
        build = build_s.split('.')
        for ident in build:
            if not _valid_ident(ident, allow_leading_zero=True):
                return None
    return (major, minor, patch, pre, build)


def _cmp_ident(a: str, b: str) -> int:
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


def compare_versions(v1, v2) -> int:
    """Compare two parsed versions by precedence. Returns -1, 0, 1."""
    for i in range(3):
        if v1[i] != v2[i]:
            return -1 if v1[i] < v2[i] else 1
    p1, p2 = v1[3], v2[3]
    if p1 is None and p2 is None:
        return 0
    if p1 is None:
        return 1
    if p2 is None:
        return -1
    for a, b in zip(p1, p2):
        c = _cmp_ident(a, b)
        if c != 0:
            return c
    if len(p1) != len(p2):
        return -1 if len(p1) < len(p2) else 1
    return 0


def solve(lines):
    valid = []
    invalid_count = 0
    for idx, line in enumerate(lines):
        stripped = line.rstrip('\n')
        if stripped == '':
            continue
        parsed = parse_version(stripped)
        if parsed is None:
            invalid_count += 1
        else:
            valid.append((idx, stripped, parsed))
    # stable sort by precedence
    from functools import cmp_to_key
    valid.sort(key=cmp_to_key(lambda a, b: compare_versions(a[2], b[2])))
    out = [v[1] for v in valid]
    out.append(f"invalid {invalid_count}")
    return "\n".join(out)


def selftest():
    # Rule: MAJOR/MINOR/PATCH no leading zeros
    assert parse_version("01.0.0") is None
    assert parse_version("0.0.0") is not None
    assert parse_version("1.0.0") is not None
    # 30 digits max
    assert parse_version("1" * 30 + ".0.0") is not None
    assert parse_version("1" * 31 + ".0.0") is None
    # Prerelease numeric identifiers no leading zero
    assert parse_version("1.0.0-01") is None
    assert parse_version("1.0.0-0") is not None
    assert parse_version("1.0.0-alpha.01") is None
    assert parse_version("1.0.0-alpha.0") is not None
    # Build identifiers allow leading zeros
    assert parse_version("1.0.0+01") is not None
    assert parse_version("1.0.0+a.01") is not None
    # Empty identifiers invalid
    assert parse_version("1.0.0-") is None
    assert parse_version("1.0.0+") is None
    assert parse_version("1.0.0-a..b") is None
    assert parse_version("1.0.0+a..b") is None
    # Spaces and extra chars invalid
    assert parse_version(" 1.0.0") is None
    assert parse_version("1.0.0 ") is None
    assert parse_version("1.0.0-x y") is None
    # Precedence: release > prerelease
    p_release = parse_version("1.0.0")
    p_pre = parse_version("1.0.0-alpha")
    assert compare_versions(p_pre, p_release) == -1
    # Numeric < non-numeric
    p_num = parse_version("1.0.0-1")
    p_alpha = parse_version("1.0.0-alpha")
    assert compare_versions(p_num, p_alpha) == -1
    # Numeric compare numerically
    assert compare_versions(parse_version("1.0.0-2"), parse_version("1.0.0-11")) == -1
    # Fewer identifiers lower
    assert compare_versions(parse_version("1.0.0-alpha"), parse_version("1.0.0-alpha.1")) == -1
    # BUILD ignored
    assert compare_versions(parse_version("1.0.0+a"), parse_version("1.0.0+b")) == 0
    # Stable sort in solve
    out = solve(["1.0.0+b", "1.0.0+a", "1.0.0"])
    assert out == "1.0.0+b\n1.0.0+a\n1.0.0\ninvalid 0", out
    # Example
    example = [
        "1.0.0",
        "1.0.0-alpha",
        "1.0.0-alpha.1",
        "1.0.0-beta.11",
        "1.0.0-beta.2",
        "01.0.0",
        "2.0.0+build.5",
    ]
    expected = (
        "1.0.0-alpha\n"
        "1.0.0-alpha.1\n"
        "1.0.0-beta.2\n"
        "1.0.0-beta.11\n"
        "1.0.0\n"
        "2.0.0+build.5\n"
        "invalid 1"
    )
    assert solve(example) == expected, solve(example)


if __name__ == "__main__":
    selftest()
    data = sys.stdin.read().splitlines()
    result = solve(data)
    sys.stdout.write(result + "\n")
