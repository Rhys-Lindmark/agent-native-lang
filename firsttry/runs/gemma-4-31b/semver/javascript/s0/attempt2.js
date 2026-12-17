const fs = require('fs');

function solve() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);
    
    const validVersions = [];
    let invalidCount = 0;

    // Regex for SemVer 2.0.0
    // Major, Minor, Patch: digits, no leading zeros unless it's just '0'
    const num = '(0|[1-9]\\d{0,29})';
    // Prerelease identifier: [0-9A-Za-z-]. 
    const preId = '([0-9A-Za-z-]+)';
    // Build identifier: [0-9A-Za-z-]
    const buildId = '([0-9A-Za-z-]+)';

    const semverRegex = new RegExp(
        `^(${num})\\.(${num})\\.(${num})(?:-(${preId}(?:\\.${preId})*))?(?:\\+(${buildId}(?:\\.${buildId})*))?$`
    );

    for (let line of lines) {
        // Skip empty lines (including those with only whitespace if they are truly empty)
        if (line === '' || line.trim() === '' && line.length === 0) {
            // The prompt says "empty lines are skipped", but we must be careful 
            // not to skip lines that are just whitespace if they are considered "invalid".
            // Usually, "empty lines" means lines with length 0 or only \r\n.
            if (line.trim() === '') continue; 
        }
        if (line === '') continue;

        const match = line.match(semverRegex);
        if (!match) {
            invalidCount++;
            continue;
        }

        // Validate Prerelease identifiers for leading zeros (numeric identifiers must not have leading zeros)
        let isValid = true;
        if (match[4]) {
            const parts = match[4].split('.');
            for (const part of parts) {
                if (/^\d+$/.test(part) && part.length > 1 && part[0] === '0') {
                    isValid = false;
                    break;
                }
            }
        }

        if (!isValid) {
            invalidCount++;
            continue;
        }

        validVersions.push({
            original: line,
            major: BigInt(match[1]),
            minor: BigInt(match[2]),
            patch: BigInt(match[3]),
            prerelease: match[4] ? match[4].split('.') : null,
            index: validVersions.length
        });
    }

    validVersions.sort((a, b) => {
        // 1. Compare Major, Minor, Patch numerically
        if (a.major !== b.major) return a.major < b.major ? -1 : 1;
        if (a.minor !== b.minor) return a.minor < b.minor ? -1 : 1;
        if (a.patch !== b.patch) return a.patch < b.patch ? -1 : 1;

        // 2. Prerelease precedence: 
        // A version with a PRERELEASE is lower than one without.
        if (a.prerelease === null && b.prerelease === null) return 0;
        if (a.prerelease === null) return 1; 
        if (b.prerelease === null) return -1;

        // 3. Compare Prerelease identifiers
        const len = Math.min(a.prerelease.length, b.prerelease.length);
        for (let i = 0; i < len; i++) {
            const idA = a.prerelease[i];
            const idB = b.prerelease[i];
            const isNumA = /^\d+$/.test(idA);
            const isNumB = /^\d+$/.test(idB);

            if (isNumA && isNumB) {
                const bigA = BigInt(idA);
                const bigB = BigInt(idB);
                if (bigA !== bigB) return bigA < bigB ? -1 : 1;
            } else if (!isNumA && !isNumB) {
                if (idA < idB) return -1;
                if (idA > idB) return 1;
            } else {
                // Numeric identifiers have lower precedence than non-numeric identifiers.
                return isNumA ? -1 : 1;
            }
        }
        // If all shared identifiers are equal, the one with fewer identifiers is lower.
        return a.prerelease.length - b.prerelease.length;
    });

    // Output valid versions
    for (let i = 0; i < validVersions.length; i++) {
        process.stdout.write(validVersions[i].original + '\n');
    }
    // Output invalid count
    process.stdout.write(`invalid ${invalidCount}\n`);
}

solve();
