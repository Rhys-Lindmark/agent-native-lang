import re
import sys
from functools import cmp_to_key


# Regex for a valid semantic version per the task description.
_SEMVER_RE = re.compile(
    r"^(0|[1-9][0-9]{0,29})"          # MAJOR
    r"\.(0|[1-9][0-9]{0,29})"         # MINOR
    r"\.(0|[1-9][0-9]{0,29})"         # PATCH
    r"(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"  # PRERELEASE
    r"(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$"  # BUILD
)

_NUMERIC_ID_RE = re.compile(r"^[0-9]+$")


def parse_version(line):
    """Return a parsed tuple for a valid version line, or None if invalid."""
    m = _SEMVER_RE.match(line)
    if not m:
        return None
    major_s, minor_s, patch_s, pre_s, build_s = m.groups()

    # Validate prerelease identifiers: numeric ones must not have leading zero.
    pre = None
    if pre_s is not None:
        pre = pre_s.split(".")
        for ident in pre:
            if not ident:
                return None
            if _NUMERIC_ID_RE.match(ident):
                if len(ident) > 1 and ident[0] == "0":
                    return None

    # Build identifiers only need to be nonempty runs; regex already guarantees.
    build = build_s.split(".") if build_s is not None else None

    return (int(major_s), int(minor_s), int(patch_s), pre, build)


def _cmp_prerelease(a, b):
    """Compare two prerelease identifier lists (both not None)."""
    i = 0
    while i < len(a) and i < len(b):
        x, y = a[i], b[i]
        xn = _NUMERIC_ID_RE.match(x) is not None
        yn = _NUMERIC_ID_RE.match(y) is not None
        if xn and yn:
            xi, yi = int(x), int(y)
            if xi != yi:
                return -1 if xi < yi else 1
        elif xn and not yn:
            return -1
        elif not xn and yn:
            return 1
        else:
            if x != y:
                return -1 if x < y else 1
        i += 1
    if len(a) != len(b):
        return -1 if len(a) < len(b) else 1
    return 0


def compare_versions(p, q):
    """Compare two parsed versions by precedence. Build ignored."""
    for i in range(3):
        if p[i] != q[i]:
            return -1 if p[i] < q[i] else 1

    pa, pb = p[3], q[3]
    if pa is None and pb is None:
        return 0
    if pa is None:
        return 1
    if pb is None:
        return -1
    return _cmp_prerelease(pa, pb)


def sort_versions(lines):
    """Return (sorted_valid_lines, invalid_count)."""
    valid = []  # list of (parsed, original_line, index)
    invalid = 0
    for idx, line in enumerate(lines):
        parsed = parse_version(line)
        if parsed is None:
            invalid += 1
        else:
            valid.append((parsed, line, idx))

    def cmp(a, b):
        c = compare_versions(a[0], b[0])
        if c != 0:
            return c
        # Stable: preserve input order for equal precedence.
        return -1 if a[2] < b[2] else (1 if a[2] > b[2] else 0)

    valid.sort(key=cmp_to_key(cmp))
    return [v[1] for v in valid], invalid


def selftest():
    # --- Parsing validity rules ---
    assert parse_version("1.0.0") is not None
    assert parse_version("0.0.0") is not None
    assert parse_version("1.0.0-alpha") is not None
    assert parse_version("1.0.0-alpha.1") is not None
    assert parse_version("1.0.0-alpha.beta") is not None
    assert parse_version("1.0.0-0") is not None
    assert parse_version("1.0.0-0.3.7") is not None
    assert parse_version("1.0.0-x-y-z.--") is not None
    assert parse_version("1.0.0+20130313144700") is not None
    assert parse_version("1.0.0+001") is not None  # build leading zeros ok
    assert parse_version("1.0.0+exp.sha.5114f85") is not None
    assert parse_version("1.0.0-alpha+001") is not None

    # Leading zero in numeric components invalid
    assert parse_version("01.0.0") is None
    assert parse_version("1.01.0") is None
    assert parse_version("1.0.01") is None
    # Leading zero in numeric prerelease identifier invalid
    assert parse_version("1.0.0-01") is None
    assert parse_version("1.0.0-alpha.01") is None

    # Wrong shapes invalid
    assert parse_version("") is None
    assert parse_version("1") is None
    assert parse_version("1.0") is None
    assert parse_version("1.0.0.0") is None
    assert parse_version(" 1.0.0") is None
    assert parse_version("1.0.0 ") is None
    assert parse_version("1.0.0-alpha..1") is None
    assert parse_version("1.0.0-") is None
    assert parse_version("1.0.0+") is None
    assert parse_version("1.0.0-alpha+") is None
    assert parse_version("1.0.0-+build") is None
    assert parse_version("1.0.0+build.") is None
    assert parse_version("1.0.0-alpha_beta") is None
    assert parse_version("v1.0.0") is None
    assert parse_version("1.0.0-alpha+build+extra") is None

    # 30 digits allowed, 31 digits not
    assert parse_version("1" * 30 + ".0.0") is not None
    assert parse_version("1" * 31 + ".0.0") is None

    # --- Precedence rules ---
    def cmp_lines(a, b):
        pa = parse_version(a)
        pb = parse_version(b)
        assert pa is not None and pb is not None
        return compare_versions(pa, pb)

    # Numeric core
    assert cmp_lines("1.0.0", "2.0.0") == -1
    assert cmp_lines("2.0.0", "1.0.0") == 1
    assert cmp_lines("1.0.0", "1.0.0") == 0
    assert cmp_lines("1.0.0", "1.0.1") == -1
    assert cmp_lines("1.0.0", "1.1.0") == -1

    # Prerelease lower than release
    assert cmp_lines("1.0.0-alpha", "1.0.0") == -1
    assert cmp_lines("1.0.0", "1.0.0-alpha") == 1

    # Numeric vs non-numeric identifier
    assert cmp_lines("1.0.0-1", "1.0.0-alpha") == -1
    assert cmp_lines("1.0.0-alpha", "1.0.0-1") == 1

    # Numeric identifiers compared numerically
    assert cmp_lines("1.0.0-2", "1.0.0-11") == -1
    assert cmp_lines("1.0.0-11", "1.0.0-2") == 1

    # Non-numeric compared by ASCII
    assert cmp_lines("1.0.0-alpha", "1.0.0-beta") == -1
    assert cmp_lines("1.0.0-beta", "1.0.0-alpha") == 1
    assert cmp_lines("1.0.0-Alpha", "1.0.0-alpha") == -1  # 'A'(65) < 'a'(97)

    # Fewer identifiers lower if shared equal
    assert cmp_lines("1.0.0-alpha", "1.0.0-alpha.1") == -1
    assert cmp_lines("1.0.0-alpha.1", "1.0.0-alpha") == 1
    assert cmp_lines("1.0.0-alpha.1", "1.0.0-alpha.beta") == -1

    # Build ignored for precedence
    assert cmp_lines("1.0.0+build1", "1.0.0+build2") == 0
    assert cmp_lines("1.0.0+build", "1.0.0") == 0
    assert cmp_lines("1.0.0-alpha+b1", "1.0.0-alpha") == 0

    # --- Sorting behavior ---
    sample = [
        "1.0.0",
        "1.0.0-alpha",
        "1.0.0-alpha.1",
        "1.0.0-beta.11",
        "1.0.0-beta.2",
        "01.0.0",
        "2.0.0+build.5",
    ]
    out, inv = sort_versions(sample)
    assert inv == 1
    assert out == [
        "1.0.0-alpha",
        "1.0.0-alpha.1",
        "1.0.0-beta.2",
        "1.0.0-beta.11",
        "1.0.0",
        "2.0.0+build.5",
    ]

    # Stability: equal precedence keeps input order
    out2, inv2 = sort_versions(["1.0.0+b", "1.0.0+a", "1.0.0"])
    assert inv2 == 0
    assert out2 == ["1.0.0+b", "1.0.0+a", "1.0.0"]

    # Empty input
    out3, inv3 = sort_versions([])
    assert out3 == [] and inv3 == 0


def main():
    data = sys.stdin.read()
    lines = data.split("\n")
    # Remove a single trailing empty caused by final newline; but empty lines
    # are skipped anyway, so just filter empties.
    lines = [ln for ln in lines if ln != ""]

    ordered, invalid = sort_versions(lines)
    out = ordered + ["invalid " + str(invalid)]
    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
