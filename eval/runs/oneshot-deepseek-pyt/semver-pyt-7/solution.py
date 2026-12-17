import sys
import re

# Regex for a valid semver line
# We'll parse manually to enforce all rules, but a regex helps with structure.
_SEMVER_RE = re.compile(
    r"^(?P<major>0|[1-9][0-9]*)\.(?P<minor>0|[1-9][0-9]*)\.(?P<patch>0|[1-9][0-9]*)"
    r"(?:-(?P<prerelease>[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
    r"(?:\+(?P<build>[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$"
)

_IDENT_RE = re.compile(r"^[0-9A-Za-z-]+$")


def _valid_numeric_ident(ident: str) -> bool:
    """Numeric identifier must not have leading zero unless it's exactly '0'."""
    if not ident.isdigit():
        return False
    if len(ident) > 1 and ident[0] == '0':
        return False
    return True


def _valid_ident(ident: str, numeric_rule: bool) -> bool:
    if not _IDENT_RE.match(ident):
        return False
    if numeric_rule and ident.isdigit():
        return _valid_numeric_ident(ident)
    return True


def parse_semver(line: str):
    """
    Returns a tuple (major, minor, patch, prerelease_list_or_None, build_list_or_None)
    or None if invalid.
    """
    m = _SEMVER_RE.match(line)
    if not m:
        return None
    major_s = m.group("major")
    minor_s = m.group("minor")
    patch_s = m.group("patch")
    # Check digit length <= 30
    if len(major_s) > 30 or len(minor_s) > 30 or len(patch_s) > 30:
        return None
    major = int(major_s)
    minor = int(minor_s)
    patch = int(patch_s)

    pre_s = m.group("prerelease")
    build_s = m.group("build")

    prerelease = None
    if pre_s is not None:
        parts = pre_s.split(".")
        for p in parts:
            if not _valid_ident(p, numeric_rule=True):
                return None
        prerelease = parts

    build = None
    if build_s is not None:
        parts = build_s.split(".")
        for p in parts:
            if not _valid_ident(p, numeric_rule=False):
                return None
        build = parts

    return (major, minor, patch, prerelease, build)


def compare_prerelease(a, b):
    """
    Compare two prerelease lists (both not None).
    Returns -1, 0, 1.
    """
    i = 0
    while i < len(a) and i < len(b):
        x = a[i]
        y = b[i]
        x_num = x.isdigit()
        y_num = y.isdigit()
        if x_num and y_num:
            xi = int(x)
            yi = int(y)
            if xi < yi:
                return -1
            if xi > yi:
                return 1
        elif x_num and not y_num:
            return -1
        elif not x_num and y_num:
            return 1
        else:
            # both non-numeric, compare ASCII
            if x < y:
                return -1
            if x > y:
                return 1
        i += 1
    if len(a) < len(b):
        return -1
    if len(a) > len(b):
        return 1
    return 0


def compare_semver(v1, v2):
    """
    Compare two parsed semver tuples (build ignored).
    Returns -1, 0, 1.
    """
    m1, mi1, p1, pre1, _ = v1
    m2, mi2, p2, pre2, _ = v2
    if m1 != m2:
        return -1 if m1 < m2 else 1
    if mi1 != mi2:
        return -1 if mi1 < mi2 else 1
    if p1 != p2:
        return -1 if p1 < p2 else 1
    # same core
    if pre1 is None and pre2 is None:
        return 0
    if pre1 is None:
        return 1  # no prerelease is higher
    if pre2 is None:
        return -1
    return compare_prerelease(pre1, pre2)


class _SortKey:
    """Wrapper to use functools.cmp_to_key."""
    __slots__ = ("parsed", "index", "line")
    def __init__(self, parsed, index, line):
        self.parsed = parsed
        self.index = index
        self.line = line


def _cmp_key(a: _SortKey, b: _SortKey):
    c = compare_semver(a.parsed, b.parsed)
    if c != 0:
        return c
    # stable: input order
    if a.index < b.index:
        return -1
    if a.index > b.index:
        return 1
    return 0


def sort_semvers(lines):
    """
    Given list of input lines, return (sorted_valid_lines, invalid_count).
    """
    import functools
    valid = []
    invalid_count = 0
    for idx, line in enumerate(lines):
        parsed = parse_semver(line)
        if parsed is None:
            invalid_count += 1
        else:
            valid.append(_SortKey(parsed, idx, line))
    valid.sort(key=functools.cmp_to_key(_cmp_key))
    return [v.line for v in valid], invalid_count


def process_input(text: str) -> str:
    """
    Process raw input text, return output text.
    """
    lines = text.split("\n")
    # Remove trailing empty from final newline if present: split gives '' at end.
    # We skip empty lines anyway, so just filter.
    non_empty = [ln for ln in lines if ln != ""]
    sorted_lines, invalid_count = sort_semvers(non_empty)
    out = sorted_lines + [f"invalid {invalid_count}"]
    return "\n".join(out) + "\n"


def selftest():
    # Rule: empty lines skipped
    assert process_input("\n1.0.0\n\n") == "1.0.0\ninvalid 0\n"

    # Rule: basic valid
    assert parse_semver("1.0.0") == (1, 0, 0, None, None)
    assert parse_semver("1.0.0-alpha") == (1, 0, 0, ["alpha"], None)
    assert parse_semver("1.0.0-alpha.1") == (1, 0, 0, ["alpha", "1"], None)
    assert parse_semver("1.0.0+build.5") == (1, 0, 0, None, ["build", "5"])
    assert parse_semver("1.0.0-alpha+build") == (1, 0, 0, ["alpha"], ["build"])

    # Rule: no leading zero in major/minor/patch
    assert parse_semver("01.0.0") is None
    assert parse_semver("0.0.0") is not None
    assert parse_semver("1.00.0") is None
    assert parse_semver("1.0.00") is None

    # Rule: up to 30 digits
    assert parse_semver("1" * 30 + ".0.0") is not None
    assert parse_semver("1" * 31 + ".0.0") is None

    # Rule: no spaces / extra chars
    assert parse_semver(" 1.0.0") is None
    assert parse_semver("1.0.0 ") is None
    assert parse_semver("1.0.0-") is None
    assert parse_semver("1.0.0+") is None
    assert parse_semver("1.0") is None
    assert parse_semver("1.0.0.0") is None

    # Rule: prerelease numeric identifiers no leading zero
    assert parse_semver("1.0.0-01") is None
    assert parse_semver("1.0.0-0") is not None
    assert parse_semver("1.0.0-alpha.01") is None
    assert parse_semver("1.0.0-alpha.0") is not None

    # Rule: build allows leading zeros
    assert parse_semver("1.0.0+01") is not None
    assert parse_semver("1.0.0+00") is not None

    # Rule: prerelease identifier chars
    assert parse_semver("1.0.0-a-b") is not None
    assert parse_semver("1.0.0-a_b") is None
    assert parse_semver("1.0.0-") is None
    assert parse_semver("1.0.0-a..b") is None

    # Rule: precedence
    v = lambda s: parse_semver(s)
    assert compare_semver(v("1.0.0"), v("2.0.0")) == -1
    assert compare_semver(v("1.0.0"), v("1.1.0")) == -1
    assert compare_semver(v("1.0.0"), v("1.0.1")) == -1
    assert compare_semver(v("1.0.0"), v("1.0.0")) == 0

    # prerelease lower than no prerelease
    assert compare_semver(v("1.0.0-alpha"), v("1.0.0")) == -1
    assert compare_semver(v("1.0.0"), v("1.0.0-alpha")) == 1

    # numeric vs non-numeric in prerelease
    assert compare_semver(v("1.0.0-1"), v("1.0.0-alpha")) == -1
    assert compare_semver(v("1.0.0-alpha"), v("1.0.0-1")) == 1

    # numeric compare numerically
    assert compare_semver(v("1.0.0-2"), v("1.0.0-11")) == -1
    assert compare_semver(v("1.0.0-11"), v("1.0.0-2")) == 1

    # non-numeric ASCII
    assert compare_semver(v("1.0.0-alpha"), v("1.0.0-beta")) == -1
    assert compare_semver(v("1.0.0-beta"), v("1.0.0-alpha")) == 1

    # fewer identifiers is lower
    assert compare_semver(v("1.0.0-alpha"), v("1.0.0-alpha.1")) == -1
    assert compare_semver(v("1.0.0-alpha.1"), v("1.0.0-alpha")) == 1

    # build ignored
    assert compare_semver(v("1.0.0+a"), v("1.0.0+b")) == 0
    assert compare_semver(v("1.0.0+a"), v("1.0.0")) == 0

    # stable sort for equal precedence
    out = process_input("1.0.0+b\n1.0.0+a\n")
    assert out == "1.0.0+b\n1.0.0+a\ninvalid 0\n"

    # Example from task
    example_input = (
        "1.0.0\n"
        "1.0.0-alpha\n"
        "1.0.0-alpha.1\n"
        "1.0.0-beta.11\n"
        "1.0.0-beta.2\n"
        "01.0.0\n"
        "2.0.0+build.5\n"
    )
    expected = (
        "1.0.0-alpha\n"
        "1.0.0-alpha.1\n"
        "1.0.0-beta.2\n"
        "1.0.0-beta.11\n"
        "1.0.0\n"
        "2.0.0+build.5\n"
        "invalid 1\n"
    )
    assert process_input(example_input) == expected

    # Invalid count across multiple
    out = process_input("01.0.0\n1.0.0\nbad\n\n1.0.0-01\n")
    assert out == "1.0.0\ninvalid 3\n"

    # 30 digit numbers compare numerically
    big1 = "1" + "0" * 29 + ".0.0"
    big2 = "9" * 30 + ".0.0"
    out = process_input(big2 + "\n" + big1 + "\n")
    assert out == big1 + "\n" + big2 + "\ninvalid 0\n"


if __name__ == "__main__":
    data = sys.stdin.read()
    sys.stdout.write(process_input(data))
