"use strict";

const fs = require('fs');

/**
 * Validates and parses a SemVer string.
 * Returns an object for comparison or null if invalid.
 */
function parseVersion(line) {
    // Regex explanation:
    // ^ and $ ensure the whole line matches
    // (\d+)\.(\d+)\.(\d+) : Major, Minor, Patch (no leading zeros except 0)
    // (?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))? : Optional Prerelease
    // (?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))? : Optional Build
    const regex = /^(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$/;
    const match = line.match(regex);

    if (!match) return null;

    const majorStr = match[1];
    const minorStr = match[2];
    const patchStr = match[3];
    const prereleaseStr = match[4];
    const buildStr = match[5];

    // Check for leading zeros in Major, Minor, Patch
    const hasLeadingZero = (s) => s.length > 1 && s[0] === '0';
    if (hasLeadingZero(majorStr) || hasLeadingZero(minorStr) || hasLeadingZero(patchStr)) {
        return null;
    }

    // Validate Prerelease identifiers (no leading zeros for numeric-only identifiers)
    if (prereleaseStr) {
        const ids = prereleaseStr.split('.');
        for (const id of ids) {
            if (/^\d+$/.test(id) && hasLeadingZero(id)) {
                return null;
            }
        }
    }

    // Use BigInt for version numbers to handle up to 30 digits
    return {
        major: BigInt(majorStr),
        minor: BigInt(minorStr),
        patch: BigInt(patchStr),
        prerelease: prereleaseStr ? prereleaseStr.split('.') : null,
        original: line
    };
}

function compareVersions(a, b) {
    if (a.major !== b.major) return a.major < b.major ? -1 : 1;
    if (a.minor !== b.minor) return a.minor < b.minor ? -1 : 1;
    if (a.patch !== b.patch) return a.patch < b.patch ? -1 : 1;

    // Prerelease precedence:
    // Version with prerelease < version without prerelease
    if (a.prerelease && !b.prerelease) return -1;
    if (!a.prerelease && b.prerelease) return 1;
    if (!a.prerelease && !b.prerelease) return 0;

    // Both have prereleases, compare identifier by identifier
    const len = Math.min(a.prerelease.length, b.prerelease.length);
    for (let i = 0; i < len; i++) {
        const idA = a.prerelease[i];
        const idB = b.prerelease[i];
        const isNumA = /^\d+$/.test(idA);
        const isNumB = /^\d+$/.test(idB);

        if (isNumA && isNumB) {
            const nA = BigInt(idA);
            const nB = BigInt(idB);
            if (nA !== nB) return nA < nB ? -1 : 1;
        } else if (!isNumA && !isNumB) {
            if (idA !== idB) return idA < idB ? -1 : 1;
        } else {
            // Numeric identifiers are lower than non-numeric identifiers
            return isNumA ? -1 : 1;
        }
    }

    // If all shared identifiers are equal, the one with fewer identifiers is lower
    if (a.prerelease.length !== b.prerelease.length) {
        return a.prerelease.length < b.prerelease.length ? -1 : 1;
    }

    return 0;
}

function main() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);
    
    const validVersions = [];
    let invalidCount = 0;

    for (const line of lines) {
        if (line.trim() === '' && line === '') continue; // Skip truly empty lines
        if (line === '') continue; // Skip empty lines

        const parsed = parseVersion(line);
        if (parsed) {
            validVersions.push(parsed);
        } else {
            invalidCount++;
        }
    }

    // Stable sort using a custom comparator
    validVersions.sort((a, b) => {
        const cmp = compareVersions(a, b);
        return cmp;
    });

    const output = validVersions.map(v => v.original).join('\n');
    if (output) {
        process.stdout.write(output + '\n');
    }
    process.stdout.write(`invalid ${invalidCount}\n`);
}

main();
