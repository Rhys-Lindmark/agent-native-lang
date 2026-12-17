import re
import sys


def parse_version(line):
    """Parse a line as a semantic version. Return a tuple or None if invalid."""
    # MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
    m = re.fullmatch(
        r'(0|[1-9][0-9]{0,29})\.(0|[1-9][0-9]{0,29})\.(0|[1-9][0-9]{0,29})'
        r'(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?'
        r'(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?',
        line,
    )
    if not m:
        return None
    major = int(m.group(1))
    minor = int(m.group(2))
    patch = int(m.group(3))
    pre_str = m.group(4)
    pre = None
    if pre_str is not None:
        pre = pre_str.split('.')
        for ident in pre:
            if ident.isdigit() and len(ident) > 1 and ident[0] == '0':
                return None
    return (major, minor, patch, pre, line)


def cmp_pre_ident(a, b):
    a_num = a.isdigit()
    b_num = b.isdigit()
    if a_num and b_num:
        ai = int(a)
        bi = int(b)
        return (ai > bi) - (ai < bi)
    if a_num and not b_num:
        return -1
    if not a_num and b_num:
        return 1
    return (a > b) - (a < b)


def cmp_versions(v1, v2):
    """Compare two parsed versions by precedence. Build ignored."""
    for i in range(3):
        if v1[i] != v2[i]:
            return -1 if v1[i] < v2[i] else 1
    p1 = v1[3]
    p2 = v2[3]
    if p1 is None and p2 is None:
        return 0
    if p1 is None:
        return 1
    if p2 is None:
        return -1
    for a, b in zip(p1, p2):
        c = cmp_pre_ident(a, b)
        if c != 0:
            return c
    if len(p1) < len(p2):
        return -1
    if len(p1) > len(p2):
        return 1
    return 0


def sort_versions(lines):
    """Return (sorted valid lines, invalid count)."""
    valid = []
    invalid = 0
    for line in lines:
        if line == '':
            continue
        parsed = parse_version(line)
        if parsed is None:
            invalid += 1
        else:
            valid.append(parsed)
    # stable sort using cmp via key wrapper
    import functools
    valid.sort(key=functools.cmp_to_key(cmp_versions))
    return [v[4] for v in valid], invalid


def selftest():
    # Rule: basic valid parse
    assert parse_version('1.0.0') is not None
    assert parse_version('0.0.0') is not None
    # Rule: leading zero in numeric parts invalid
    assert parse_version('01.0.0') is None
    assert parse_version('1.00.0') is None
    assert parse_version('1.0.00') is None
    # Rule: up to 30 digits allowed, 31 invalid
    assert parse_version('1' * 30 + '.0.0') is not None
    assert parse_version('1' * 31 + '.0.0') is None
    # Rule: prerelease numeric identifier no leading zero
    assert parse_version('1.0.0-01') is None
    assert parse_version('1.0.0-0') is not None
    assert parse_version('1.0.0-alpha.01') is None
    # Rule: prerelease identifiers non-empty, alnum hyphen
    assert parse_version('1.0.0-') is None
    assert parse_version('1.0.0-a..b') is None
    assert parse_version('1.0.0-a_b') is None
    assert parse_version('1.0.0-a-b') is not None
    # Rule: build allows leading zeros
    assert parse_version('1.0.0+01') is not None
    assert parse_version('1.0.0+') is None
    assert parse_version('1.0.0+a..b') is None
    # Rule: spaces invalid
    assert parse_version(' 1.0.0') is None
    assert parse_version('1.0.0 ') is None
    # Rule: precedence numeric
    assert cmp_versions(parse_version('1.0.0'), parse_version('2.0.0')) == -1
    assert cmp_versions(parse_version('1.2.0'), parse_version('1.10.0')) == -1
    # Rule: prerelease lower than release
    assert cmp_versions(parse_version('1.0.0-alpha'), parse_version('1.0.0')) == -1
    # Rule: numeric < non-numeric
    assert cmp_versions(parse_version('1.0.0-1'), parse_version('1.0.0-alpha')) == -1
    # Rule: numeric compare numerically
    assert cmp_versions(parse_version('1.0.0-2'), parse_version('1.0.0-11')) == -1
    # Rule: fewer identifiers lower
    assert cmp_versions(parse_version('1.0.0-alpha'), parse_version('1.0.0-alpha.1')) == -1
    # Rule: build ignored
    assert cmp_versions(parse_version('1.0.0+a'), parse_version('1.0.0+b')) == 0
    # Rule: stable sort order
    lines = ['1.0.0', '1.0.0-alpha', '1.0.0-alpha.1', '1.0.0-beta.11',
             '1.0.0-beta.2', '01.0.0', '2.0.0+build.5']
    out, inv = sort_versions(lines)
    assert out == ['1.0.0-alpha', '1.0.0-alpha.1', '1.0.0-beta.2',
                   '1.0.0-beta.11', '1.0.0', '2.0.0+build.5']
    assert inv == 1
    # Empty lines skipped
    out2, inv2 = sort_versions(['', '1.0.0', '', '2.0.0', ''])
    assert out2 == ['1.0.0', '2.0.0']
    assert inv2 == 0
    # Stable order for equal precedence (build ignored)
    out3, _ = sort_versions(['1.0.0+z', '1.0.0+a', '1.0.0'])
    assert out3 == ['1.0.0+z', '1.0.0+a', '1.0.0']


def main():
    lines = sys.stdin.read().split('\n')
    # Remove trailing empty line artifact from final newline
    if lines and lines[-1] == '':
        lines.pop()
    out, inv = sort_versions(lines)
    for line in out:
        sys.stdout.write(line + '\n')
    sys.stdout.write('invalid ' + str(inv) + '\n')


if __name__ == "__main__":
    selftest()
    main()
