const fs = require('fs');

function solve() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);
    
    const validVersions = [];
    let invalidCount = 0;

    // Regex for SemVer 2.0.0
    // Major, Minor, Patch: digits, no leading zeros unless it's just '0'
    const num = '(0|[1-9]\\d{0,29})';
    // Prerelease identifier: [0-9A-Za-z-]. If numeric, no leading zero.
    const preId = '([0-9A-Za-z-]+)';
    // Build identifier: [0-9A-Za-z-]
    const buildId = '([0-9A-Za-z-]+)';

    const semverRegex = new RegExp(
        `^(${num})\\.(${num})\\.(${num})(?:-(${preId}(?:\\.${preId})*))?(?:\\+(${buildId}(?:\\.${buildId})*))?$`
    );

    for (let line of lines) {
        if (line.trim() === '' && line === '') continue; // Skip truly empty lines
        if (line === '') continue;

        const match = line.match(semverRegex);
        if (!match) {
            invalidCount++;
            continue;
        }

        // Validate Prerelease identifiers for leading zeros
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
        if (a.major !== b.major) return a.major < b.major ? -1 : 1;
        if (a.minor !== b.minor) return a.minor < b.minor ? -1 : 1;
        if (a.patch !== b.patch) return a.patch < b.patch ? -1 : 1;

        // Prerelease precedence
        if (a.prerelease === null && b.prerelease === null) return 0;
        if (a.prerelease === null) return 1; // Version without prerelease is higher
        if (b.prerelease === null) return -1;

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
                // Numeric is lower than non-numeric
                return isNumA ? -1 : 1;
            }
        }
        return a.prerelease.length - b.prerelease.length;
    });

    // Since sort() in Node 22 is stable, we don't strictly need to handle index 
    // manually for equal precedence, but the prompt mentions keeping input order.
    // Array.prototype.sort is stable in V8 since version 7.0.

    process.stdout.write(validVersions.map(v => v.original).join('\n'));
    if (validVersions.length > 0) process.stdout.write('\n');
    process.stdout.write(`invalid ${invalidCount}\n`);
}

solve();
