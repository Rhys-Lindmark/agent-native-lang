import re
import sys


# ---------- parsing / validation ----------

_NUM = r"(?:0|[1-9][0-9]*)"
_IDENT = r"[0-9A-Za-z-]+"
_PRERELEASE = r"(?:%s)(?:\.(?:%s))*" % (_IDENT, _IDENT)
_BUILD = r"(?:%s)(?:\.(?:%s))*" % (_IDENT, _IDENT)

_SEMVER_RE = re.compile(
    r"^(%s)\.(%s)\.(%s)(?:-(%s))?(?:\+(%s))?$" % (_NUM, _NUM, _NUM, _PRERELEASE, _BUILD)
)


def _valid_prerelease(pre):
    """pre is the raw PRERELEASE text (without leading '-')."""
    for ident in pre.split("."):
        if ident == "":
            return False
        if not re.fullmatch(_IDENT, ident):
            return False
        if ident.isdigit():
            # numeric identifier: no leading zero unless it's exactly "0"
            if len(ident) > 1 and ident[0] == "0":
                return False
    return True


def parse_version(line):
    """Return a parsed tuple, or None if invalid."""
    m = _SEMVER_RE.match(line)
    if not m:
        return None
    major_s, minor_s, patch_s, pre, build = m.groups()
    if pre is not None and not _valid_prerelease(pre):
        return None
    # extra safety: numeric parts already constrained by regex; length <= 30
    if len(major_s) > 30 or len(minor_s) > 30 or len(patch_s) > 30:
        return None
    return (int(major_s), int(minor_s), int(patch_s), pre, build)


# ---------- precedence comparison ----------

def _compare_prerelease(a, b):
    """Compare two prerelease strings (both non-None). Return -1/0/1."""
    a_ids = a.split(".")
    b_ids = b.split(".")
    i = 0
    while i < len(a_ids) and i < len(b_ids):
        x, y = a_ids[i], b_ids[i]
        x_num = x.isdigit()
        y_num = y.isdigit()
        if x_num and y_num:
            xi, yi = int(x), int(y)
            if xi < yi:
                return -1
            if xi > yi:
                return 1
        elif x_num and not y_num:
            return -1
        elif not x_num and y_num:
            return 1
        else:
            if x < y:
                return -1
            if x > y:
                return 1
        i += 1
    if len(a_ids) < len(b_ids):
        return -1
    if len(a_ids) > len(b_ids):
        return 1
    return 0


def compare_versions(v1, v2):
    """Compare two parsed versions by precedence (build ignored)."""
    for idx in (0, 1, 2):
        if v1[idx] < v2[idx]:
            return -1
        if v1[idx] > v2[idx]:
            return 1
    p1, p2 = v1[3], v2[3]
    if p1 is None and p2 is None:
        return 0
    if p1 is None:
        return 1
    if p2 is None:
        return -1
    return _compare_prerelease(p1, p2)


# ---------- main processing ----------

def process(lines):
    """Given an iterable of input lines, return the output text."""
    valid = []  # list of (line, parsed)
    invalid_count = 0
    for raw in lines:
        line = raw.rstrip("\n")
        if line == "":
            continue
        parsed = parse_version(line)
        if parsed is None:
            invalid_count += 1
        else:
            valid.append((line, parsed))

    # stable sort by precedence
    import functools
    def cmp(a, b):
        return compare_versions(a[1], b[1])
    valid.sort(key=functools.cmp_to_key(cmp))

    out = [v[0] for v in valid]
    out.append("invalid %d" % invalid_count)
    return "\n".join(out) + ("\n" if out else "")


def main():
    data = sys.stdin.read().splitlines()
    sys.stdout.write(process(data))


# ---------- selftest ----------

def selftest():
    # valid basics
    assert parse_version("1.0.0") is not None
    assert parse_version("0.0.0") is not None
    assert parse_version("1.0.0-alpha") is not None
    assert parse_version("1.0.0-alpha.1") is not None
    assert parse_version("1.0.0+build.5") is not None
    assert parse_version("1.0.0-rc.1+build.001") is not None
    assert parse_version("1.0.0-alpha-1") is not None
    assert parse_version("1.0.0-0") is not None

    # invalid leading zeros in numbers
    assert parse_version("01.0.0") is None
    assert parse_version("1.01.0") is None
    assert parse_version("1.0.01") is None

    # invalid prerelease numeric leading zero
    assert parse_version("1.0.0-01") is None
    assert parse_version("1.0.0-alpha.01") is None
    assert parse_version("1.0.0-0.01") is None

    # build allows leading zeros
    assert parse_version("1.0.0+01") is not None
    assert parse_version("1.0.0+00.01") is not None

    # invalid characters / structure
    assert parse_version("1.0") is None
    assert parse_version("1.0.0.0") is None
    assert parse_version("1.0.0-") is None
    assert parse_version("1.0.0+") is None
    assert parse_version("1.0.0-alpha..1") is None
    assert parse_version("1.0.0-alpha.") is None
    assert parse_version("1.0.0-+b") is None
    assert parse_version(" 1.0.0") is None
    assert parse_version("1.0.0 ") is None
    assert parse_version("1.0.0-alpha_1") is None
    assert parse_version("v1.0.0") is None

    # 30-digit boundary
    assert parse_version("1" * 30 + ".0.0") is not None
    assert parse_version("1" * 31 + ".0.0") is None

    # comparison: numeric parts
    assert compare_versions(parse_version("1.0.0"), parse_version("2.0.0")) == -1
    assert compare_versions(parse_version("1.0.0"), parse_version("1.1.0")) == -1
    assert compare_versions(parse_version("1.0.0"), parse_version("1.0.1")) == -1
    assert compare_versions(parse_version("10.0.0"), parse_version("9.0.0")) == 1

    # prerelease lower than release
    assert compare_versions(parse_version("1.0.0-alpha"), parse_version("1.0.0")) == -1
    assert compare_versions(parse_version("1.0.0"), parse_version("1.0.0-alpha")) == 1

    # prerelease identifier comparison
    assert compare_versions(parse_version("1.0.0-alpha"), parse_version("1.0.0-beta")) == -1
    assert compare_versions(parse_version("1.0.0-alpha.1"), parse_version("1.0.0-alpha.2")) == -1
    assert compare_versions(parse_version("1.0.0-beta.2"), parse_version("1.0.0-beta.11")) == -1

    # numeric lower than non-numeric
    assert compare_versions(parse_version("1.0.0-1"), parse_version("1.0.0-alpha")) == -1
    assert compare_versions(parse_version("1.0.0-alpha"), parse_version("1.0.0-1")) == 1

    # fewer identifiers lower
    assert compare_versions(parse_version("1.0.0-alpha"), parse_version("1.0.0-alpha.1")) == -1
    assert compare_versions(parse_version("1.0.0-alpha.1"), parse_version("1.0.0-alpha")) == 1

    # build ignored
    assert compare_versions(parse_version("1.0.0+a"), parse_version("1.0.0+b")) == 0
    assert compare_versions(parse_version("1.0.0-alpha+x"), parse_version("1.0.0-alpha+y")) == 0

    # full processing: example
    example_in = [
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
        "invalid 1\n"
    )
    assert process(example_in) == expected

    # empty lines skipped
    assert process(["", "1.0.0", "", "0.0.0"]) == "0.0.0\n1.0.0\ninvalid 0\n"

    # stability: equal precedence keeps input order
    out = process(["1.0.0+a", "1.0.0+b", "1.0.0"])
    assert out == "1.0.0+a\n1.0.0+b\n1.0.0\ninvalid 0\n"

    # all invalid
    assert process(["bad", "worse"]) == "invalid 2\n"


if __name__ == "__main__":
    main()
