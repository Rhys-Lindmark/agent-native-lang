import * as fs from 'fs';

interface VersionParts {
    major: bigint;
    minor: bigint;
    patch: bigint;
    prerelease: string[] | null; // null means no prerelease
    raw: string;
}

function isValidInteger(s: string): boolean {
    if (s.length === 0) return false;
    if (!/^[0-9]+$/.test(s)) return false;
    if (s.length > 1 && s[0] === '0') return false;
    return true;
}

function isValidPrereleaseIdentifier(s: string): boolean {
    if (s.length === 0) return false;
    if (!/^[0-9A-Za-z-]+$/.test(s)) return false;
    // If it's all digits, check for leading zero
    if (/^[0-9]+$/.test(s)) {
        if (s.length > 1 && s[0] === '0') return false;
    }
    return true;
}

function isValidBuildIdentifier(s: string): boolean {
    if (s.length === 0) return false;
    if (!/^[0-9A-Za-z-]+$/.test(s)) return false;
    return true;
}

function parseVersion(line: string): VersionParts | null {
    // MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
    
    // Split off build metadata first if present
    let rest = line;
    const plusIndex = rest.indexOf('+');
    let buildPart: string | null = null;
    if (plusIndex !== -1) {
        buildPart = rest.substring(plusIndex + 1);
        rest = rest.substring(0, plusIndex);
        
        // Validate build part
        if (buildPart.length === 0) return null;
        const buildIds = buildPart.split('.');
        for (const id of buildIds) {
            if (!isValidBuildIdentifier(id)) return null;
        }
    }
    
    // Now rest should be MAJOR.MINOR.PATCH or MAJOR.MINOR.PATCH-PRERELEASE
    let coreAndPre = rest;
    let preReleasePart: string | null = null;
    
    const dashIndex = coreAndPre.indexOf('-');
    if (dashIndex !== -1) {
        preReleasePart = coreAndPre.substring(dashIndex + 1);
        coreAndPre = coreAndPre.substring(0, dashIndex);
        
        // Validate prerelease part
        if (preReleasePart.length === 0) return null;
        const preIds = preReleasePart.split('.');
        for (const id of preIds) {
            if (!isValidPrereleaseIdentifier(id)) return null;
        }
    }
    
    // coreAndPre should be MAJOR.MINOR.PATCH
    const parts = coreAndPre.split('.');
    if (parts.length !== 3) return null;
    
    const [majorStr, minorStr, patchStr] = parts;
    
    if (!isValidInteger(majorStr)) return null;
    if (!isValidInteger(minorStr)) return null;
    if (!isValidInteger(patchStr)) return null;
    
    // Ensure no extra characters were missed (already handled by strict parsing above)
    // Check that the original line doesn't have spaces or other chars outside what we parsed
    // Our parsing reconstructs the structure. Let's verify the reconstruction matches.
    // Actually, since we split strictly, if any invalid char was in the numeric parts, isValidInteger fails.
    // If invalid char in prerelease/build, those validators fail.
    // What about something like "1.0.0-"? dashIndex=5, preReleasePart="", length 0 -> invalid. Good.
    // What about "1.0.0+"? plusIndex=5, buildPart="", length 0 -> invalid. Good.
    // What about "1.0.0-alpha+b"? 
    // First split on '+': build="b", rest="1.0.0-alpha". Then split rest on '-': pre="alpha", core="1.0.0". Valid.
    
    let prerelease: string[] | null = null;
    if (preReleasePart !== null) {
        prerelease = preReleasePart.split('.');
    }
    
    return {
        major: BigInt(majorStr),
        minor: BigInt(minorStr),
        patch: BigInt(patchStr),
        prerelease: prerelease,
        raw: line
    };
}

function compareNumericIdentifiers(a: string, b: string): number {
    const bigA = BigInt(a);
    const bigB = BigInt(b);
    if (bigA < bigB) return -1;
    if (bigA > bigB) return 1;
    return 0;
}

function compareAlphaIdentifiers(a: string, b: string): number {
    if (a < b) return -1;
    if (a > b) return 1;
    return 0;
}

function comparePrerelease(a: string[], b: string[]): number {
    const lenA = a.length;
    const lenB = b.length;
    const minLen = Math.min(lenA, lenB);
    
    for (let i = 0; i < minLen; i++) {
        const idA = a[i];
        const idB = b[i];
        
        const isNumA = /^[0-9]+$/.test(idA);
        const isNumB = /^[0-9]+$/.test(idB);
        
        if (isNumA && isNumB) {
            const cmp = compareNumericIdentifiers(idA, idB);
            if (cmp !== 0) return cmp;
        } else if (isNumA && !isNumB) {
            return -1; // numeric lower than non-numeric
        } else if (!isNumA && isNumB) {
            return 1;
        } else {
            const cmp = compareAlphaIdentifiers(idA, idB);
            if (cmp !== 0) return cmp;
        }
    }
    
    // All shared identifiers equal
    if (lenA < lenB) return -1;
    if (lenA > lenB) return 1;
    return 0;
}

function compareVersions(v1: VersionParts, v2: VersionParts): number {
    // Compare Major
    if (v1.major < v2.major) return -1;
    if (v1.major > v2.major) return 1;
    
    // Compare Minor
    if (v1.minor < v2.minor) return -1;
    if (v1.minor > v2.minor) return 1;
    
    // Compare Patch
    if (v1.patch < v2.patch) return -1;
    if (v1.patch > v2.patch) return 1;
    
    // Prerelease comparison
    // A version with prerelease is lower than one without
    if (v1.prerelease !== null && v2.prerelease === null) return -1;
    if (v1.prerelease === null && v2.prerelease !== null) return 1;
    if (v1.prerelease !== null && v2.prerelease !== null) {
        return comparePrerelease(v1.prerelease, v2.prerelease);
    }
    
    return 0;
}

function main() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);
    
    const validVersions: VersionParts[] = [];
    let invalidCount = 0;
    
    for (const line of lines) {
        if (line.length === 0) continue;
        
        const parsed = parseVersion(line);
        if (parsed === null) {
            invalidCount++;
        } else {
            validVersions.push(parsed);
        }
    }
    
    // Stable sort by precedence
    // We need to keep input order for equal precedence.
    // Array.prototype.sort in V8 (Node.js) is stable.
    // But to be absolutely sure and explicit, we can map to indices or use a comparator that checks index if needed?
    // The spec says "Lines with equal precedence keep their input order."
    // Standard JS sort is stable in modern engines (ES2019+). Node 22 supports this.
    
    validVersions.sort((a, b) => {
        return compareVersions(a, b);
    });
    
    const outputLines: string[] = [];
    for (const v of validVersions) {
        outputLines.push(v.raw);
    }
    outputLines.push(`invalid ${invalidCount}`);
    
    process.stdout.write(outputLines.join('\n') + '\n');
}

main();
