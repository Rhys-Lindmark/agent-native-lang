import re
import sys


def parse_version(line):
    """Return a tuple key for precedence, or None if invalid."""
    # Split off build metadata
    if '+' in line:
        core_pre, build = line.split('+', 1)
        if not _valid_build(build):
            return None
    else:
        core_pre = line

    # Split off prerelease
    if '-' in core_pre:
        core, pre = core_pre.split('-', 1)
        if not _valid_prerelease(pre):
            return None
    else:
        core = core_pre
        pre = None

    parts = core.split('.')
    if len(parts) != 3:
        return None
    nums = []
    for p in parts:
        if not _valid_numeric(p):
            return None
        nums.append(int(p))

    # Build comparison key
    if pre is None:
        pre_key = (1,)
    else:
        ids = pre.split('.')
        id_keys = []
        for ident in ids:
            if ident.isdigit():
                id_keys.append((0, int(ident), ''))
            else:
                id_keys.append((1, 0, ident))
        pre_key = (0, tuple(id_keys))

    return (nums[0], nums[1], nums[2], pre_key)


def _valid_numeric(s):
    if not s or not s.isdigit():
        return False
    if len(s) > 1 and s[0] == '0':
        return False
    if len(s) > 30:
        return False
    return True


def _valid_ident(s, allow_leading_zero):
    if not s:
        return False
    for ch in s:
        if not (ch.isalnum() or ch == '-'):
            return False
    if s.isdigit() and not allow_leading_zero:
        if len(s) > 1 and s[0] == '0':
            return False
    return True


def _valid_prerelease(pre):
    if not pre:
        return False
    for ident in pre.split('.'):
        if not _valid_ident(ident, allow_leading_zero=False):
            return False
    return True


def _valid_build(build):
    if not build:
        return False
    for ident in build.split('.'):
        if not _valid_ident(ident, allow_leading_zero=True):
            return False
    return True


def solve(lines):
    valid = []
    invalid_count = 0
    for line in lines:
        if line == '':
            continue
        key = parse_version(line)
        if key is None:
            invalid_count += 1
        else:
            valid.append((key, line))
    valid.sort(key=lambda x: x[0])  # stable sort keeps input order for ties
    out = [v[1] for v in valid]
    out.append(f"invalid {invalid_count}")
    return out


def selftest():
    # Basic precedence
    assert parse_version("1.0.0") is not None
    assert parse_version("1.0.0-alpha") is not None
    assert parse_version("1.0.0-alpha.1") is not None
    assert parse_version("1.0.0+build.5") is not None

    # Invalid: leading zero in major
    assert parse_version("01.0.0") is None
    assert parse_version("0.0.0") is not None

    # Invalid: leading zero in numeric prerelease identifier
    assert parse_version("1.0.0-01") is None
    assert parse_version("1.0.0-0") is not None
    assert parse_version("1.0.0-0a") is not None

    # Build allows leading zeros
    assert parse_version("1.0.0+01") is not None

    # Invalid chars / spaces
    assert parse_version("1.0.0 ") is None
    assert parse_version(" 1.0.0") is None
    assert parse_version("1.0.0-") is None
    assert parse_version("1.0.0+") is None
    assert parse_version("1.0.0-a..b") is None
    assert parse_version("1.0.0-a_b") is None

    # Too many digits
    assert parse_version("1" * 31 + ".0.0") is None
    assert parse_version("1" * 30 + ".0.0") is not None

    # Precedence: prerelease lower than release
    k_rel = parse_version("1.0.0")
    k_pre = parse_version("1.0.0-alpha")
    assert k_pre < k_rel

    # Numeric < non-numeric
    assert parse_version("1.0.0-1") < parse_version("1.0.0-a")

    # Numeric comparison
    assert parse_version("1.0.0-2") < parse_version("1.0.0-11")

    # Fewer identifiers is lower
    assert parse_version("1.0.0-alpha") < parse_version("1.0.0-alpha.1")

    # Build ignored
    assert parse_version("1.0.0+a") == parse_version("1.0.0+b")
    assert parse_version("1.0.0-a+x") == parse_version("1.0.0-a+y")

    # Stable sort
    result = solve(["1.0.0+a", "1.0.0+b", "1.0.0-alpha"])
    assert result == ["1.0.0-alpha", "1.0.0+a", "1.0.0+b", "invalid 0"]

    # Empty lines skipped
    result = solve(["", "1.0.0", "", "bad"])
    assert result == ["1.0.0", "invalid 1"]

    # Example from task
    example = [
        "1.0.0",
        "1.0.0-alpha",
        "1.0.0-alpha.1",
        "1.0.0-beta.11",
        "1.0.0-beta.2",
        "01.0.0",
        "2.0.0+build.5",
    ]
    expected = [
        "1.0.0-alpha",
        "1.0.0-alpha.1",
        "1.0.0-beta.2",
        "1.0.0-beta.11",
        "1.0.0",
        "2.0.0+build.5",
        "invalid 1",
    ]
    assert solve(example) == expected

    # ASCII ordering for non-numeric
    assert parse_version("1.0.0-A") < parse_version("1.0.0-a")
    assert parse_version("1.0.0-a") < parse_version("1.0.0-b")


if __name__ == "__main__":
    data = sys.stdin.read().splitlines()
    for line in solve(data):
        sys.stdout.write(line + "\n")
