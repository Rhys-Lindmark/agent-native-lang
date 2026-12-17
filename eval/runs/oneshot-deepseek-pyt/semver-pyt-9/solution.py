import re
import sys

# Regex for a valid semantic version
# MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
# Numbers: no leading zero unless "0", up to 30 digits
_NUM = r"(?:0|[1-9][0-9]{0,29})"
_IDENT = r"[0-9A-Za-z-]+"
_PRERELEASE = r"(?:[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)"
_BUILD = r"(?:[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)"

_SEMVER_RE = re.compile(
    r"^(" + _NUM + r")\.(" + _NUM + r")\.(" + _NUM + r")"
    r"(?:-(" + _PRERELEASE + r"))?"
    r"(?:\+(" + _BUILD + r"))?$"
)


def parse_version(line):
    """Return a tuple (major, minor, patch, prerelease_list_or_None) or None if invalid."""
    m = _SEMVER_RE.match(line)
    if not m:
        return None
    major_s, minor_s, patch_s, pre_s, _build_s = m.groups()
    # Validate prerelease numeric identifiers (no leading zero unless "0")
    pre_list = None
    if pre_s is not None:
        parts = pre_s.split(".")
        for p in parts:
            if p.isdigit():
                if len(p) > 1 and p[0] == "0":
                    return None
        pre_list = parts
    return (int(major_s), int(minor_s), int(patch_s), pre_list)


def compare_versions(a, b):
    """Compare two parsed versions by precedence. Returns -1, 0, or 1."""
    # Compare major, minor, patch
    for i in range(3):
        if a[i] < b[i]:
            return -1
        if a[i] > b[i]:
            return 1
    # Prerelease handling
    pa = a[3]
    pb = b[3]
    if pa is None and pb is None:
        return 0
    if pa is None:
        return 1  # no prerelease is higher
    if pb is None:
        return -1
    # Both have prerelease
    for x, y in zip(pa, pb):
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
            if x < y:
                return -1
            if x > y:
                return 1
    if len(pa) < len(pb):
        return -1
    if len(pa) > len(pb):
        return 1
    return 0


def sort_versions(lines):
    """Given a list of lines, return (sorted_valid_lines, invalid_count)."""
    valid = []
    invalid_count = 0
    for idx, line in enumerate(lines):
        parsed = parse_version(line)
        if parsed is None:
            invalid_count += 1
        else:
            valid.append((parsed, idx, line))
    # Stable sort: sort by precedence, then by original index
    from functools import cmp_to_key

    def cmp(item_a, item_b):
        c = compare_versions(item_a[0], item_b[0])
        if c != 0:
            return c
        return item_a[1] - item_b[1]

    valid.sort(key=cmp_to_key(cmp))
    return [v[2] for v in valid], invalid_count


def solve(text):
    lines = text.split("\n")
    # Remove trailing empty line artifact from split if text ends with newline
    # But we must skip empty lines anyway
    non_empty = [ln for ln in lines if ln != ""]
    sorted_lines, invalid_count = sort_versions(non_empty)
    out = sorted_lines + ["invalid " + str(invalid_count)]
    return "\n".join(out)


def selftest():
    # Rule: basic valid parse
    assert parse_version("1.0.0") == (1, 0, 0, None)
    assert parse_version("1.0.0-alpha") == (1, 0, 0, ["alpha"])
    assert parse_version("1.0.0-alpha.1") == (1, 0, 0, ["alpha", "1"])
    assert parse_version("2.0.0+build.5") == (2, 0, 0, None)
    assert parse_version("1.0.0-alpha+build") == (1, 0, 0, ["alpha"])

    # Rule: leading zero in major/minor/patch invalid
    assert parse_version("01.0.0") is None
    assert parse_version("1.01.0") is None
    assert parse_version("1.0.01") is None
    assert parse_version("0.0.0") == (0, 0, 0, None)

    # Rule: up to 30 digits
    big = "1" * 30
    assert parse_version(big + ".0.0") is not None
    too_big = "1" * 31
    assert parse_version(too_big + ".0.0") is None

    # Rule: prerelease numeric identifier no leading zero
    assert parse_version("1.0.0-01") is None
    assert parse_version("1.0.0-0") == (1, 0, 0, ["0"])
    assert parse_version("1.0.0-a.01") is None
    assert parse_version("1.0.0-a.0") == (1, 0, 0, ["a", "0"])

    # Rule: build identifiers allow leading zeros
    assert parse_version("1.0.0+01") == (1, 0, 0, None)

    # Rule: invalid characters / spaces
    assert parse_version("1.0.0 ") is None
    assert parse_version(" 1.0.0") is None
    assert parse_version("1.0") is None
    assert parse_version("1.0.0-") is None
    assert parse_version("1.0.0+") is None
    assert parse_version("1.0.0-a..b") is None
    assert parse_version("1.0.0+a..b") is None
    assert parse_version("1.0.0-a_b") is None

    # Rule: precedence basic
    assert compare_versions(parse_version("1.0.0"), parse_version("2.0.0")) == -1
    assert compare_versions(parse_version("1.0.0"), parse_version("1.0.0")) == 0
    assert compare_versions(parse_version("1.0.0"), parse_version("1.0.1")) == -1

    # Rule: prerelease lower than no prerelease
    assert compare_versions(parse_version("1.0.0-alpha"), parse_version("1.0.0")) == -1
    assert compare_versions(parse_version("1.0.0"), parse_version("1.0.0-alpha")) == 1

    # Rule: numeric < non-numeric
    assert compare_versions(parse_version("1.0.0-1"), parse_version("1.0.0-a")) == -1
    assert compare_versions(parse_version("1.0.0-a"), parse_version("1.0.0-1")) == 1

    # Rule: numeric compare numerically
    assert compare_versions(parse_version("1.0.0-2"), parse_version("1.0.0-11")) == -1

    # Rule: fewer identifiers lower if all shared equal
    assert compare_versions(parse_version("1.0.0-alpha"), parse_version("1.0.0-alpha.1")) == -1

    # Rule: build ignored
    assert compare_versions(parse_version("1.0.0+a"), parse_version("1.0.0+b")) == 0
    assert compare_versions(parse_version("1.0.0+a"), parse_version("1.0.0")) == 0

    # Rule: stable order for equal precedence
    lines = ["1.0.0+b", "1.0.0+a", "1.0.0"]
    sorted_lines, inv = sort_versions(lines)
    assert sorted_lines == ["1.0.0+b", "1.0.0+a", "1.0.0"]
    assert inv == 0

    # Rule: invalid count
    sorted_lines, inv = sort_versions(["1.0.0", "bad", "01.0.0"])
    assert sorted_lines == ["1.0.0"]
    assert inv == 2

    # Example test
    example = (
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
        "invalid 1"
    )
    assert solve(example) == expected

    # Empty lines skipped
    assert solve("\n1.0.0\n\nbad\n\n") == "1.0.0\ninvalid 1"


if __name__ == "__main__":
    data = sys.stdin.read()
    sys.stdout.write(solve(data))
