const readline = require('readline');

function validateVersion(version) {
    const regex = /^(\d+)\.(\d+)\.(\d+)(?:-((?:[0-9A-Za-z-]+\.?)*[0-9A-Za-z-]+))?(?:\+((?:[0-9A-Za-z-]+\.?)*[0-9A-Za-z-]+))?$/;
    const match = version.match(regex);
    if (!match) return null;

    const [_, major, minor, patch, prerelease, build] = match;

    // Check for leading zeros in numeric parts
    if ((major.length > 1 && major[0] === '0') ||
        (minor.length > 1 && minor[0] === '0') ||
        (patch.length > 1 && patch[0] === '0')) {
        return null;
    }

    return { major: parseInt(major, 10), minor: parseInt(minor, 10), patch: parseInt(patch, 10), prerelease, build, original: version };
}

function parsePrerelease(prerelease) {
    if (!prerelease) return [];
    return prerelease.split('.').map(id => {
        if (/^\d+$/.test(id)) {
            if (id.length > 1 && id[0] === '0') return null; // invalid leading zero
            return { type: 'numeric', value: parseInt(id, 10) };
        }
        return { type: 'alpha', value: id };
    }).filter(id => id !== null);
}

function compareVersions(a, b) {
    if (a.major !== b.major) return a.major - b.major;
    if (a.minor !== b.minor) return a.minor - b.minor;
    if (a.patch !== b.patch) return a.patch - b.patch;

    const aPrerelease = parsePrerelease(a.prerelease);
    const bPrerelease = parsePrerelease(b.prerelease);

    const aHasPrerelease = aPrerelease.length > 0;
    const bHasPrerelease = bPrerelease.length > 0;

    if (aHasPrerelease && !bHasPrerelease) return -1;
    if (!aHasPrerelease && bHasPrerelease) return 1;
    if (!aHasPrerelease && !bHasPrerelease) return 0;

    const len = Math.min(aPrerelease.length, bPrerelease.length);
    for (let i = 0; i < len; i++) {
        const aId = aPrerelease[i];
        const bId = bPrerelease[i];

        if (aId.type === 'numeric' && bId.type === 'numeric') {
            const cmp = aId.value - bId.value;
            if (cmp !== 0) return cmp;
        } else if (aId.type === 'numeric' && bId.type === 'alpha') {
            return -1;
        } else if (aId.type === 'alpha' && bId.type === 'numeric') {
            return 1;
        } else {
            const cmp = aId.value.localeCompare(bId.value);
            if (cmp !== 0) return cmp;
        }
    }

    return aPrerelease.length - bPrerelease.length;
}

async function main() {
    const rl = readline.createInterface({
        input: process.stdin,
        output: process.stdout,
        terminal: false
    });

    const lines = [];
    const invalidCount = { count: 0 };

    for await (const line of rl) {
        if (line.trim() === '') continue;

        const version = validateVersion(line);
        if (version === null) {
            invalidCount.count++;
        } else {
            lines.push(version);
        }
    }

    lines.sort((a, b) => {
        const cmp = compareVersions(a, b);
        if (cmp !== 0) return cmp;
        return 0; // maintain input order for equal precedence
    });

    for (const { original } of lines) {
        console.log(original);
    }

    console.log(`invalid ${invalidCount.count}`);
}

main().catch(err => {
    console.error('ERR');
    process.exit(0);
});
