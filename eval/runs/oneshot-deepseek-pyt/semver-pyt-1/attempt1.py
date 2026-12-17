import sys
import re
from functools import cmp_to_key

_NUM_RE = r"(?:0|[1-9][0-9]*)"
_IDENT_RE = r"[0-9A-Za-z-]+"
_PRERELEASE_RE = rf"{_IDENT_RE}(?:\.{_IDENT_RE})*"
_BUILD_RE = rf"{_IDENT_RE}(?:\.{_IDENT_RE})*"

_VERSION_RE = re.compile(
    rf"^({_NUM_RE})\.({_NUM_RE})\.({_NUM_RE})"
    rf"(?:-({_PRERELEASE_RE}))?"
    rf"(?:\+({_BUILD_RE}))?$"
)

_DIGITS_RE = re.compile(r"^[0-9]+$")


def _valid_prerelease(prerelease):
    if prerelease is None:
        return True
    for ident in prerelease.split("."):
        if not ident:
            return False
        if _DIGITS_RE.match(ident):
            if len(ident) > 1 and ident[0] == "0":
                return False
    return True


def parse_version(line):
    """Return (major, minor, patch, prerelease_or_None, build) or None if invalid."""
    m = _VERSION_RE.match(line)
    if m is None:
        return None
    major_s, minor_s, patch_s, pre, build = m.groups()
    # Numeric core fields: up to 30 digits, no leading zero (already enforced by regex).
    if len(major_s) > 30 or len(minor_s) > 30 or len(patch_s) > 30:
        return None
    if not _valid_prerelease(pre):
        return None
    return (int(major_s), int(minor_s), int(patch_s), pre, build)


def _cmp_ident(a, b):
    a_num = bool(_DIGITS_RE.match(a))
    b_num = bool(_DIGITS_RE.match(b))
    if a_num and b_num:
        ia, ib = int(a), int(b)
        return (ia > ib) - (ia < ib)
    if a_num != b_num:
        # numeric is lower than non-numeric
        return -1 if a_num else 1
    return (a > b) - (a < b)


def _cmp_prerelease(a, b):
    # None means no prerelease (higher precedence).
    if a is None and b is None:
        return 0
    if a is None:
        return 1
    if b is None:
        return -1
    ai = a.split(".")
    bi = b.split(".")
    for x, y in zip(ai, bi):
        c = _cmp_ident(x, y)
        if c != 0:
            return c
    return (len(ai) > len(bi)) - (len(ai) < len(bi))


def compare_versions(va, vb):
    """Compare two parsed versions by precedence (build ignored)."""
    for i in range(3):
        if va[i] != vb[i]:
            return -1 if va[i] < vb[i] else 1
    return _cmp_prerelease(va[3], vb[3])


def sort_versions(lines):
    valid = []
    invalid_count = 0
    for idx, line in enumerate(lines):
        parsed = parse_version(line)
        if parsed is None:
            invalid_count += 1
        else:
            valid.append((idx, line, parsed))

    # Stable sort: equal precedence keeps input order (Python sort is stable).
    valid.sort(key=cmp_to_key(lambda a, b: compare_versions(a[2], b[2])))
    return [line for _, line, _ in valid], invalid_count


def selftest():
    # Core parsing / validity
    assert parse_version("1.0.0") is not None
    assert parse_version("0.0.0") is not None
    assert parse_version("1.0.0-alpha") is not None
    assert parse_version("1.0.0-alpha.1") is not None
    assert parse_version("1.0.0-0") is not None
    assert parse_version("1.0.0-00") is None
    assert parse_version("1.0.0-01") is None
    assert parse_version("1.0.0-0a") is not None
    assert parse_version("1.0.0-a.01") is None
    assert parse_version("1.0.0-a.0") is not None
    assert parse_version("1.0.0+build.5") is not None
    assert parse_version("1.0.0+01") is not None
    assert parse_version("01.0.0") is None
    assert parse_version("1.01.0") is None
    assert parse_version("1.0.01") is None
    assert parse_version("1.0") is None
    assert parse_version("1.0.0.0") is None
    assert parse_version("1.0.0 ") is None
    assert parse_version(" 1.0.0") is None
    assert parse_version("1.0.0-") is None
    assert parse_version("1.0.0+") is None
    assert parse_version("1.0.0-a..b") is None
    assert parse_version("1.0.0+a..b") is None
    assert parse_version("1.0.0-a_b") is None
    assert parse_version("1.0.0-α") is None
    assert parse_version("1.0.0-a+b+c") is None
    assert parse_version("1.0.0-a+b") is not None
    assert parse_version("1.0.0--") is not None
    assert parse_version("1.0.0-.") is None
    assert parse_version("1.0.0+.") is None
    assert parse_version("1.0.0-a.") is None
    assert parse_version("1.0.0-.a") is None

    # 30-digit fields allowed; 31 digits invalid
    thirty = "9" * 30
    assert parse_version(f"{thirty}.0.0") is not None
    assert parse_version(f"{'9'*31}.0.0") is None
    assert parse_version(f"1.{'9'*31}.0") is None
    assert parse_version(f"1.0.{'9'*31}") is None

    # Precedence ordering
    def less(a, b):
        return compare_versions(parse_version(a), parse_version(b)) < 0

    assert less("1.0.0-alpha", "1.0.0")
    assert less("1.0.0-alpha", "1.0.0-alpha.1")
    assert less("1.0.0-alpha.1", "1.0.0-alpha.beta")
    assert less("1.0.0-alpha.beta", "1.0.0-beta")
    assert less("1.0.0-beta", "1.0.0-beta.2")
    assert less("1.0.0-beta.2", "1.0.0-beta.11")
    assert less("1.0.0-beta.11", "1.0.0-rc.1")
    assert less("1.0.0-rc.1", "1.0.0")
    assert less("1.0.0-1", "1.0.0-alpha")  # numeric < non-numeric
    assert less("1.0.0-2", "1.0.0-11")
    assert less("1.0.0-a", "1.0.0-A") is False  # ASCII: 'A' < 'a'
    assert less("1.0.0-A", "1.0.0-a")
    assert less("1.0.0-alpha", "1.0.0-alpha.0")
    assert less("1.0.0-0", "1.0.0-0.0")
    assert less("1.0.0-1", "1.0.0-1.0")
    assert less("1.0.0-a-b", "1.0.0-a-c")
    assert less("1.0.0--", "1.0.0-0")  # '-' (45) vs '0' (48): non-numeric vs numeric => numeric lower, so '-' > '0'
    assert less("1.0.0-0", "1.0.0--")
    # Build ignored
    assert compare_versions(parse_version("1.0.0+a"), parse_version("1.0.0+b")) == 0
    assert compare_versions(parse_version("1.0.0-a+x"), parse_version("1.0.0-a+y")) == 0
    # Numeric core comparison
    assert less("1.0.0", "1.0.1")
    assert less("1.0.9", "1.0.10")
    assert less("1.9.0", "1.10.0")
    assert less("9.0.0", "10.0.0")

    # Stable sort with equal precedence
    lines = ["1.0.0+b", "1.0.0+a", "1.0.0"]
    out, inv = sort_versions(lines)
    assert out == ["1.0.0+b", "1.0.0+a", "1.0.0"]
    assert inv == 0

    # Example behavior
    ex = [
        "1.0.0",
        "1.0.0-alpha",
        "1.0.0-alpha.1",
        "1.0.0-beta.11",
        "1.0.0-beta.2",
        "01.0.0",
        "2.0.0+build.5",
    ]
    out, inv = sort_versions(ex)
    assert out == [
        "1.0.0-alpha",
        "1.0.0-alpha.1",
        "1.0.0-beta.2",
        "1.0.0-beta.11",
        "1.0.0",
        "2.0.0+build.5",
    ]
    assert inv == 1


def main():
    lines = []
    for raw in sys.stdin:
        line = raw.rstrip("\n")
        if line == "":
            continue
        lines.append(line)

    out, invalid_count = sort_versions(lines)
    for line in out:
        sys.stdout.write(line + "\n")
    sys.stdout.write(f"invalid {invalid_count}\n")


if __name__ == "__main__":
    main()
