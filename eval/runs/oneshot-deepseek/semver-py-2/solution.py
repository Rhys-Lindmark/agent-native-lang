import sys
import re

# Regex for a valid semantic version line
# MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
# No leading zeros for numeric parts (except "0" itself)
NUM = r'(?:0|[1-9][0-9]*)'
IDENT = r'[0-9A-Za-z-]+'
PRERELEASE_ID = r'(?:0|[1-9][0-9]*|[0-9A-Za-z-]*[A-Za-z-][0-9A-Za-z-]*)'
PRERELEASE = rf'{PRERELEASE_ID}(?:\.{PRERELEASE_ID})*'
BUILD = rf'{IDENT}(?:\.{IDENT})*'

VERSION_RE = re.compile(
    rf'^{NUM}\.{NUM}\.{NUM}(?:-{PRERELEASE})?(?:\+{BUILD})?$'
)


def parse_version(line):
    """Parse a valid version line into a sort key and return it, or None if invalid."""
    if not VERSION_RE.match(line):
        return None

    # Split off build
    if '+' in line:
        main_part, _build = line.split('+', 1)
    else:
        main_part = line

    # Split off prerelease
    if '-' in main_part:
        core, prerelease = main_part.split('-', 1)
    else:
        core = main_part
        prerelease = None

    major_s, minor_s, patch_s = core.split('.')
    major = int(major_s)
    minor = int(minor_s)
    patch = int(patch_s)

    if prerelease is None:
        # No prerelease: higher precedence than any with prerelease
        pre_key = (1,)
    else:
        idents = prerelease.split('.')
        pre_key_list = []
        for ident in idents:
            if ident.isdigit():
                # numeric identifier: lower than non-numeric
                # Use tuple (0, int_value) for numeric
                pre_key_list.append((0, int(ident)))
            else:
                # non-numeric: ASCII order
                pre_key_list.append((1, ident))
        # Fewer identifiers is lower if all shared are equal
        # Python tuple comparison handles this naturally
        pre_key = (0, tuple(pre_key_list))

    return (major, minor, patch, pre_key)


def main():
    data = sys.stdin.read().splitlines()
    valid = []
    invalid_count = 0
    for idx, line in enumerate(data):
        if line == '':
            continue
        key = parse_version(line)
        if key is None:
            invalid_count += 1
        else:
            valid.append((key, idx, line))

    # Stable sort by key (Python's sort is stable, so equal keys keep input order)
    valid.sort(key=lambda x: x[0])

    out = [line for _, _, line in valid]
    out.append(f'invalid {invalid_count}')
    sys.stdout.write('\n'.join(out) + '\n')


if __name__ == '__main__':
    main()
