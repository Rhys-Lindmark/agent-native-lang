import * as fs from 'fs';
import * as readline from 'readline';

type Version = {
    major: bigint;
    minor: bigint;
    patch: bigint;
    prerelease?: string;
    build?: string;
    original: string;
    line: number;
};

function parseVersion(line: string, lineNum: number): Version | null {
    const match = line.match(/^(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$/);
    if (!match) return null;

    const [, majorStr, minorStr, patchStr, prerelease, build] = match;

    // Validate numeric parts
    if (majorStr.length > 30 || minorStr.length > 30 || patchStr.length > 30) return null;
    const major = BigInt(majorStr);
    const minor = BigInt(minorStr);
    const patch = BigInt(patchStr);

    // Validate prerelease if present
    if (prerelease) {
        const identifiers = prerelease.split('.');
        for (const id of identifiers) {
            if (id.length === 0) return null;
            if (/^\d+$/.test(id)) {
                // Numeric identifier - no leading zeros unless it's "0"
                if (id.length > 1 && id[0] === '0') return null;
            }
            // Must be ASCII alphanumeric or hyphen
            if (!/^[0-9A-Za-z-]+$/.test(id)) return null;
        }
    }

    // Validate build if present (no restrictions other than format)
    if (build) {
        const identifiers = build.split('.');
        for (const id of identifiers) {
            if (id.length === 0) return null;
            if (!/^[0-9A-Za-z-]+$/.test(id)) return null;
        }
    }

    return {
        major,
        minor,
        patch,
        prerelease,
        build,
        original: line,
        line: lineNum
    };
}

function comparePrerelease(a: string, b: string): number {
    if (a === undefined && b === undefined) return 0;
    if (a === undefined) return 1;
    if (b === undefined) return -1;

    const aIds = a.split('.');
    const bIds = b.split('.');

    for (let i = 0; i < Math.min(aIds.length, bIds.length); i++) {
        const aId = aIds[i];
        const bId = bIds[i];

        const aIsNum = /^\d+$/.test(aId);
        const bIsNum = /^\d+$/.test(bId);

        if (aIsNum && bIsNum) {
            const aNum = BigInt(aId);
            const bNum = BigInt(bId);
            if (aNum < bNum) return -1;
            if (aNum > bNum) return 1;
        } else if (aIsNum) {
            return -1; // numeric < non-numeric
        } else if (bIsNum) {
            return 1; // non-numeric > numeric
        } else {
            if (aId < bId) return -1;
            if (aId > bId) return 1;
        }
    }

    // All compared identifiers are equal
    return aIds.length - bIds.length;
}

function compareVersions(a: Version, b: Version): number {
    // Compare major.minor.patch numerically
    if (a.major !== b.major) return a.major < b.major ? -1 : 1;
    if (a.minor !== b.minor) return a.minor < b.minor ? -1 : 1;
    if (a.patch !== b.patch) return a.patch < b.patch ? -1 : 1;

    // Compare prerelease
    return comparePrerelease(a.prerelease, b.prerelease);
}

function main() {
    const input = readline.createInterface({
        input: process.stdin,
        output: process.stdout,
        terminal: false
    });

    const lines: string[] = [];
    let lineCount = 0;

    input.on('line', (line) => {
        lineCount++;
        lines.push(line);
    });

    input.on('close', () => {
        const versions: Version[] = [];
        const invalidCount = [0];
        const stable: string[] = [];

        for (let i = 0; i < lines.length; i++) {
            const line = lines[i];
            const version = parseVersion(line, i);
            if (version) {
                versions.push(version);
            } else if (line.trim() !== '') {
                invalidCount[0]++;
            } else {
                // Empty lines are skipped (not counted as invalid)
            }
        }

        // Sort versions with stable sort to preserve original order for equal precedence
        versions.sort((a, b) => {
            const cmp = compareVersions(a, b);
            return cmp !== 0 ? cmp : a.line - b.line;
        });

        for (const v of versions) {
            console.log(v.original);
        }

        console.log(`invalid ${invalidCount[0]}`);
    });
}

main();
