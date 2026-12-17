import * as readline from 'node:readline';

/**
 * SemVer Comparison Logic
 * 
 * Precedence:
 * 1. Major, Minor, Patch (numeric)
 * 2. Version with prerelease < version without prerelease
 * 3. Prerelease identifiers:
 *    - Numeric vs Numeric: Numeric comparison
 *    - Numeric vs Alphanumeric: Numeric is lower
 *    - Alphanumeric vs Alphanumeric: ASCII order
 *    - Shorter list of identifiers is lower if all shared are equal
 * 4. Build metadata is ignored.
 */

interface Version {
    original: string;
    major: bigint;
    minor: bigint;
    patch: bigint;
    prerelease: string[];
    index: number;
}

function isNumeric(s: string): boolean {
    return /^\d+$/.test(s);
}

function compareIdentifiers(a: string, b: string): number {
    const aNum = isNumeric(a);
    const bNum = isNumeric(b);

    if (aNum && bNum) {
        const aB = BigInt(a);
        const bB = BigInt(b);
        if (aB < bB) return -1;
        if (aB > bB) return 1;
        return 0;
    }
    if (aNum) return -1;
    if (bNum) return 1;
    
    if (a < b) return -1;
    if (a > b) return 1;
    return 0;
}

function parseVersion(line: string, index: number): Version | null {
    // Regex for SemVer 2.0.0
    // ^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)  -> Major.Minor.Patch
    // (?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))? -> Prerelease
    // (?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$ -> Build
    const regex = /^((?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*))(?:-((?:0|[1-9]\d*|[0-9a-zA-Z-]*[a-zA-Z-][0-9a-zA-Z-]*)(?:\.(?:0|[1-9]\d*|[0-9a-zA-Z-]*[a-zA-Z-][0-9a-zA-Z-]*))*))?(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$/;
    
    const match = line.match(regex);
    if (!match) return null;

    const mainParts = match[1].split('.');
    const preReleasePart = match[2];
    
    return {
        original: line,
        major: BigInt(mainParts[0]),
        minor: BigInt(mainParts[1]),
        patch: BigInt(mainParts[2]),
        prerelease: preReleasePart ? preReleasePart.split('.') : [],
        index: index
    };
}

function compareVersions(a: Version, b: Version): number {
    if (a.major !== b.major) return a.major < b.major ? -1 : 1;
    if (a.minor !== b.minor) return a.minor < b.minor ? -1 : 1;
    if (a.patch !== b.patch) return a.patch < b.patch ? -1 : 1;

    // Prerelease precedence
    if (a.prerelease.length === 0 && b.prerelease.length > 0) return 1;
    if (a.prerelease.length > 0 && b.prerelease.length === 0) return -1;
    if (a.prerelease.length === 0 && b.prerelease.length === 0) return 0;

    const len = Math.min(a.prerelease.length, b.prerelease.length);
    for (let i = 0; i < len; i++) {
        const res = compareIdentifiers(a.prerelease[i], b.prerelease[i]);
        if (res !== 0) return res;
    }

    if (a.prerelease.length < b.prerelease.length) return -1;
    if (a.prerelease.length > b.prerelease.length) return 1;
    return 0;
}

async function main() {
    const rl = readline.createInterface({
        input: process.stdin,
        terminal: false
    });

    const validVersions: Version[] = [];
    let invalidCount = 0;
    let lineIndex = 0;

    for await (const line of rl) {
        if (line.trim() === '' && line.length === 0) continue; 
        // The prompt says "empty lines are skipped", usually meaning whitespace-only or truly empty.
        // But "exactly (no other characters, no spaces)" implies we should check line content.
        if (line === '') continue;

        const parsed = parseVersion(line, lineIndex++);
        if (parsed) {
            validVersions.push(parsed);
        } else {
            invalidCount++;
        }
    }

    validVersions.sort((a, b) => {
        const cmp = compareVersions(a, b);
        if (cmp !== 0) return cmp;
        return a.index - b.index; // Stable sort
    });

    for (const v of validVersions) {
        process.stdout.write(v.original + '\n');
    }
    process.stdout.write(`invalid ${invalidCount}\n`);
}

main().catch(() => process.exit(0));
