import * as fs from 'node:fs';

/**
 * SemVer sorting implementation according to the provided rules.
 */

interface Version {
    original: string;
    major: bigint;
    minor: bigint;
    patch: bigint;
    prerelease: string[] | null; // null means no prerelease (higher precedence)
    index: number;
}

function isNumeric(s: string): boolean {
    return /^\d+$/.test(s);
}

function parseVersion(line: string, index: number): Version | null {
    // Regex breakdown:
    // ^ and $ ensure no leading/trailing spaces or characters
    // (\d+)\.(\d+)\.(\d+) -> Major, Minor, Patch
    // (-([0-9A-Za-z.-]+))? -> Optional Prerelease
    // (\+([0-9A-Za-z.-]+))? -> Optional Build
    const match = line.match(/^(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+([0-9A-Za-z.-]+))?$/);
    if (!match) return null;

    const [_, majStr, minStr, patStr, preStr, buildStr] = match;

    // Check for leading zeros in MAJOR, MINOR, PATCH
    const checkLeadingZero = (s: string) => s.length > 1 && s[0] === '0';
    if (checkLeadingZero(majStr) || checkLeadingZero(minStr) || checkLeadingZero(patStr)) return null;

    // Validate Prerelease identifiers
    let prerelease: string[] | null = null;
    if (preStr !== undefined) {
        prerelease = preStr.split('.');
        for (const id of prerelease) {
            if (id === "") return null; // Empty identifier
            if (isNumeric(id) && checkLeadingZero(id)) return null; // Leading zero in numeric id
            if (!/^[0-9A-Za-z-]+$/.test(id)) return null;
        }
    }

    // Validate Build identifiers
    if (buildStr !== undefined) {
        const buildIds = buildStr.split('.');
        for (const id of buildIds) {
            if (id === "" || !/^[0-9A-Za-z-]+$/.test(id)) return null;
        }
    }

    return {
        original: line,
        major: BigInt(majStr),
        minor: BigInt(minStr),
        patch: BigInt(patStr),
        prerelease: prerelease,
        index: index
    };
}

function compareVersions(a: Version, b: Version): number {
    if (a.major !== b.major) return a.major < b.major ? -1 : 1;
    if (a.minor !== b.minor) return a.minor < b.minor ? -1 : 1;
    if (a.patch !== b.patch) return a.patch < b.patch ? -1 : 1;

    // Precedence: version with prerelease < version without
    if (a.prerelease === null && b.prerelease === null) return 0;
    if (a.prerelease === null) return 1;
    if (b.prerelease === null) return -1;

    // Compare prerelease identifiers
    const len = Math.min(a.prerelease!.length, b.prerelease!.length);
    for (let i = 0; i < len; i++) {
        const idA = a.prerelease![i];
        const idB = b.prerelease![i];
        const numA = isNumeric(idA);
        const numB = isNumeric(idB);

        if (numA && numB) {
            const bA = BigInt(idA);
            const bB = BigInt(idB);
            if (bA !== bB) return bA < bB ? -1 : 1;
        } else if (!numA && !numB) {
            if (idA !== idB) return idA < idB ? -1 : 1;
        } else {
            // Numeric identifiers have lower precedence than non-numeric
            return numA ? -1 : 1;
        }
    }

    // If all shared identifiers are equal, the one with fewer identifiers is lower
    if (a.prerelease!.length !== b.prerelease!.length) {
        return a.prerelease!.length < b.prerelease!.length ? -1 : 1;
    }

    return 0;
}

function main() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);
    const validVersions: Version[] = [];
    let invalidCount = 0;
    let lineIdx = 0;

    for (const line of lines) {
        if (line === "") {
            lineIdx++;
            continue;
        }
        const v = parseVersion(line, lineIdx++);
        if (v) {
            validVersions.push(v);
        } else {
            invalidCount++;
            lineIdx++;
        }
    }

    // Stable sort
    validVersions.sort((a, b) => {
        const cmp = compareVersions(a, b);
        return cmp !== 0 ? cmp : a.index - b.index;
    });

    for (const v of validVersions) {
        process.stdout.write(v.original + '\n');
    }
    process.stdout.write(`invalid ${invalidCount}\n`);
}

main();
