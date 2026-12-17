import sys
import re

def is_valid_version(version):
    # Regex pattern for semantic versioning
    pattern = r'^(\d+)\.(\d+)\.(\d+)(?:-((?:[0-9A-Za-z-]+\.)*[0-9A-Za-z-]+))?(?:\+([0-9A-Za-z-\.]+))?$'
    match = re.fullmatch(pattern, version)
    if not match:
        return False

    major, minor, patch, prerelease, build = match.groups()

    # Check for leading zeros in major, minor, patch (except for single zero)
    if (len(major) > 1 and major[0] == '0') or \
       (len(minor) > 1 and minor[0] == '0') or \
       (len(patch) > 1 and patch[0] == '0'):
        return False

    # Validate prerelease if present
    if prerelease:
        identifiers = prerelease.split('.')
        for ident in identifiers:
            if not ident:
                return False
            # Check for leading zeros in numeric-only identifiers
            if ident.isdigit() and len(ident) > 1 and ident[0] == '0':
                return False
            if not re.fullmatch(r'[0-9A-Za-z-]+', ident):
                return False

    # Validate build if present (no restrictions other than format)
    if build:
        identifiers = build.split('.')
        for ident in identifiers:
            if not ident or not re.fullmatch(r'[0-9A-Za-z-]+', ident):
                return False

    return True

def parse_version(version):
    # Regex pattern for semantic versioning
    pattern = r'^(\d+)\.(\d+)\.(\d+)(?:-((?:[0-9A-Za-z-]+\.)*[0-9A-Za-z-]+))?(?:\+([0-9A-Za-z-\.]+))?$'
    match = re.fullmatch(pattern, version)
    if not match:
        raise ValueError("Invalid version format")

    major, minor, patch, prerelease, build = match.groups()
    major = int(major)
    minor = int(minor)
    patch = int(patch)

    # Parse prerelease
    prerelease_parts = []
    if prerelease:
        prerelease_parts = prerelease.split('.')
        # Convert numeric parts to int, leave others as strings
        parsed_parts = []
        for part in prerelease_parts:
            if part.isdigit():
                parsed_parts.append((True, int(part)))
            else:
                parsed_parts.append((False, part))
        prerelease_parts = parsed_parts

    return (major, minor, patch, prerelease_parts, version)

def compare_versions(v1, v2):
    # Compare two parsed versions
    major1, minor1, patch1, prerelease1, _ = v1
    major2, minor2, patch2, prerelease2, _ = v2

    # Compare major, minor, patch
    if major1 != major2:
        return -1 if major1 < major2 else 1
    if minor1 != minor2:
        return -1 if minor1 < minor2 else 1
    if patch1 != patch2:
        return -1 if patch1 < patch2 else 1

    # Compare prerelease
    has_prerelease1 = len(prerelease1) > 0
    has_prerelease2 = len(prerelease2) > 0

    if has_prerelease1 and not has_prerelease2:
        return -1
    if not has_prerelease1 and has_prerelease2:
        return 1
    if not has_prerelease1 and not has_prerelease2:
        return 0

    # Compare prerelease parts
    for i in range(min(len(prerelease1), len(prerelease2))):
        is_num1, part1 = prerelease1[i]
        is_num2, part2 = prerelease2[i]

        if is_num1 and is_num2:
            if part1 != part2:
                return -1 if part1 < part2 else 1
        elif is_num1 and not is_num2:
            return -1
        elif not is_num1 and is_num2:
            return 1
        else:  # both are strings
            if part1 != part2:
                return -1 if part1 < part2 else 1

    # If all shared identifiers are equal, the one with fewer identifiers is lower
    if len(prerelease1) != len(prerelease2):
        return -1 if len(prerelease1) < len(prerelease2) else 1

    return 0

def main():
    valid_versions = []
    invalid_count = 0
    input_lines = []

    # Read all input lines first
    for line in sys.stdin:
        line = line.rstrip('\n')
        input_lines.append(line)

    for line in input_lines:
        if not line:
            continue

        if is_valid_version(line):
            valid_versions.append(line)
        else:
            invalid_count += 1

    # Parse versions and keep track of original indices
    parsed_versions = []
    for idx, version in enumerate(valid_versions):
        try:
            parsed = parse_version(version)
            parsed_versions.append((parsed, version, idx))
        except ValueError:
            invalid_count += 1

    # Sort by precedence, maintaining original order for equal precedence
    parsed_versions.sort(key=lambda x: (compare_versions(x[0], x[0]), x[2]))

    # Output sorted valid versions
    for _, version, _ in parsed_versions:
        print(version)

    # Output invalid count
    print(f"invalid {invalid_count}")

if __name__ == "__main__":
    main()
