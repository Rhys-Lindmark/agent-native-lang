// sort_semver.ts

import * as fs from 'fs';

interface SemVerParts {
    major: string;
    minor: string;
    patch: string;
    prerelease: string[] | null; // null means no prerelease
    build: string | null;        // not used for comparison, just stored
}

function isValidInteger(s: string): boolean {
    if (s.length === 0) return false;
    if (!/^[0-9]+$/.test(s)) return false;
    if (s.length > 1 && s[0] === '0') return false;
    return true;
}

function parseSemVer(line: string): SemVerParts | null {
    // Format: MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
    
    // First, split off build metadata if present
    let remaining = line;
    let build: string | null = null;
    
    const plusIndex = remaining.indexOf('+');
    if (plusIndex !== -1) {
        build = remaining.substring(plusIndex + 1);
        remaining = remaining.substring(0, plusIndex);
        
        // Validate build identifiers
        if (build.length === 0) return null;
        const buildIds = build.split('.');
        for (const id of buildIds) {
            if (id.length === 0) return null;
            if (!/^[0-9A-Za-z-]+$/.test(id)) return null;
        }
    } else {
        // No build, but check if there's a stray '+' at end or invalid chars handled by later regex? 
        // Actually, if no '+', build is null. But we need to make sure the rest parses correctly.
    }
    
    // Now remaining should be MAJOR.MINOR.PATCH[-PRERELEASE]
    // Split off prerelease if present
    let prereleaseStr: string | null = null;
    const dashIndex = remaining.indexOf('-');
    
    if (dashIndex !== -1) {
        prereleaseStr = remaining.substring(dashIndex + 1);
        remaining = remaining.substring(0, dashIndex);
        
        // Validate prerelease identifiers
        if (prereleaseStr.length === 0) return null;
        const preIds = prereleaseStr.split('.');
        for (const id of preIds) {
            if (id.length === 0) return null;
            if (!/^[0-9A-Za-z-]+$/.test(id)) return null;
            // If identifier is all digits, must not have leading zero unless it is "0"
            if (/^[0-9]+$/.test(id)) {
                if (id.length > 1 && id[0] === '0') return null;
            }
        }
    }
    
    // Now remaining should be MAJOR.MINOR.PATCH
    const parts = remaining.split('.');
    if (parts.length !== 3) return null;
    
    const [majorStr, minorStr, patchStr] = parts;
    
    if (!isValidInteger(majorStr)) return null;
    if (!isValidInteger(minorStr)) return null;
    if (!isValidInteger(patchStr)) return null;
    
    // Check length constraint: up to 30 digits
    if (majorStr.length > 30 || minorStr.length > 30 || patchStr.length > 30) return null;
    
    let prerelease: string[] | null = null;
    if (prereleaseStr !== null) {
        prerelease = prereleaseStr.split('.');
    }
    
    return {
        major: majorStr,
        minor: minorStr,
        patch: patchStr,
        prerelease: prerelease,
        build: build
    };
}

function compareNumericStrings(a: string, b: string): number {
    // Both are valid decimal integers without leading zeros (except "0")
    if (a.length !== b.length) {
        return a.length < b.length ? -1 : 1;
    }
    if (a < b) return -1;
    if (a > b) return 1;
    return 0;
}

function comparePrereleaseIdentifiers(a: string[], b: string[]): number {
    // Compare identifier by identifier
    const minLen = Math.min(a.length, b.length);
    
    for (let i = 0; i < minLen; i++) {
        const idA = a[i];
        const idB = b[i];
        
        const isNumA = /^[0-9]+$/.test(idA);
        const isNumB = /^[0-9]+$/.test(idB);
        
        if (isNumA && isNumB) {
            // Both numeric: compare numerically
            const cmp = compareNumericStrings(idA, idB);
            if (cmp !== 0) return cmp;
        } else if (isNumA && !isNumB) {
            // Numeric is lower than non-numeric
            return -1;
        } else if (!isNumA && isNumB) {
            // Non-numeric is higher than numeric
            return 1;
        } else {
            // Both non-numeric: ASCII order
            if (idA < idB) return -1;
            if (idA > idB) return 1;
        }
    }
    
    // All shared identifiers equal, fewer identifiers is lower
    if (a.length < b.length) return -1;
    if (a.length > b.length) return 1;
    
    return 0;
}

function compareSemVer(a: SemVerParts, b: SemVerParts): number {
    // Compare major, minor, patch numerically
    let cmp = compareNumericStrings(a.major, b.major);
    if (cmp !== 0) return cmp;
    
    cmp = compareNumericStrings(a.minor, b.minor);
    if (cmp !== 0) return cmp;
    
    cmp = compareNumericStrings(a.patch, b.patch);
    if (cmp !== 0) return cmp;
    
    // Pre-release handling
    const hasPreA = a.prerelease !== null;
    const hasPreB = b.prerelease !== null;
    
    if (!hasPreA && !hasPreB) return 0;
    if (!hasPreA && hasPreB) return 1; // A (no pre) > B (with pre)
    if (hasPreA && !hasPreB) return -1; // A (with pre) < B (no pre)
    
    // Both have prerelease
    return comparePrereleaseIdentifiers(a.prerelease!, b.prerelease!);
}

function main(): void {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);
    
    interface Entry {
        originalLine: string;
        parsed: SemVerParts;
        index: number;
    }
    
    const validEntries: Entry[] = [];
    let invalidCount = 0;
    
    for (let i = 0; i < lines.length; i++) {
        const line = lines[i];
        
        // Skip empty lines
        if (line === '') continue;
        
        const parsed = parseSemVer(line);
        if (parsed === null) {
            invalidCount++;
        } else {
            validEntries.push({
                originalLine: line,
                parsed: parsed,
                index: i
            });
        }
    }
    
    // Stable sort: use index as tiebreaker for equal precedence
    validEntries.sort((a, b) => {
        const cmp = compareSemVer(a.parsed, b.parsed);
        if (cmp !== 0) return cmp;
        return a.index - b.index;
    });
    
    const outputLines: string[] = [];
    for (const entry of validEntries) {
        outputLines.push(entry.originalLine);
    }
    outputLines.push(`invalid ${invalidCount}`);
    
    process.stdout.write(outputLines.join('\n') + '\n');
}

try {
    main();
} catch (e) {
    process.stdout.write('ERR\n');
}
process.exit(0);
