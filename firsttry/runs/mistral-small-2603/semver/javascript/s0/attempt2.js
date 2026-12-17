const readline = require('readline');

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

const lines = [];
let invalidCount = 0;

rl.on('line', (line) => {
  if (line === '') return;
  lines.push(line);
});

rl.on('close', () => {
  const valid = [];
  const invalidIndices = [];

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (isValidVersion(line)) {
      valid.push({ index: i, version: line });
    } else {
      invalidCount++;
    }
  }

  // Sort by precedence while maintaining original order for equal versions
  valid.sort((a, b) => {
    const cmp = compareVersions(a.version, b.version);
    return cmp !== 0 ? cmp : a.index - b.index;
  });

  for (const { version } of valid) {
    console.log(version);
  }
  console.log(`invalid ${invalidCount}`);
});

function isValidVersion(str) {
  const regex = /^(\d+)\.(\d+)\.(\d+)(?:-((?:[0-9A-Za-z-]+\.)*[0-9A-Za-z-]+))?(?:\+((?:[0-9A-Za-z-]+\.)*[0-9A-Za-z-]+))?$/;
  const match = str.match(regex);
  if (!match) return false;

  const [_, major, minor, patch, prerelease, build] = match;

  // Check leading zeros for major, minor, patch
  if ((major.length > 1 && major[0] === '0') ||
      (minor.length > 1 && minor[0] === '0') ||
      (patch.length > 1 && patch[0] === '0')) {
    return false;
  }

  // Check prerelease identifiers
  if (prerelease) {
    const identifiers = prerelease.split('.');
    for (const id of identifiers) {
      if (id.length === 0) return false;
      if (!/^[0-9A-Za-z-]+$/.test(id)) return false;
      if (/^\d+$/.test(id) && id.length > 1 && id[0] === '0') return false;
    }
  }

  // Build identifiers can be anything within the allowed characters
  if (build) {
    const identifiers = build.split('.');
    for (const id of identifiers) {
      if (id.length === 0) return false;
      if (!/^[0-9A-Za-z-]+$/.test(id)) return false;
    }
  }

  return true;
}

function compareVersions(a, b) {
  const parseVersion = (v) => {
    const regex = /^(\d+)\.(\d+)\.(\d+)(?:-([^.]+))?(?:\+[^+]*)?$/;
    const match = v.match(regex);
    if (!match) return null;

    const [_, major, minor, patch, prerelease] = match;
    return {
      major: parseInt(major, 10),
      minor: parseInt(minor, 10),
      patch: parseInt(patch, 10),
      prerelease: prerelease ? prerelease.split('.') : null
    };
  };

  const aParsed = parseVersion(a);
  const bParsed = parseVersion(b);

  if (!aParsed || !bParsed) return 0;

  // Compare major, minor, patch
  if (aParsed.major !== bParsed.major) return aParsed.major - bParsed.major;
  if (aParsed.minor !== bParsed.minor) return aParsed.minor - bParsed.minor;
  if (aParsed.patch !== bParsed.patch) return aParsed.patch - bParsed.patch;

  // Compare prerelease
  const aHasPre = aParsed.prerelease !== null;
  const bHasPre = bParsed.prerelease !== null;

  if (aHasPre && !bHasPre) return -1;
  if (!aHasPre && bHasPre) return 1;
  if (!aHasPre && !bHasPre) return 0;

  // Compare prerelease identifiers
  const aIds = aParsed.prerelease;
  const bIds = bParsed.prerelease;
  const minLen = Math.min(aIds.length, bIds.length);

  for (let i = 0; i < minLen; i++) {
    const aId = aIds[i];
    const bId = bIds[i];

    const aIsNum = /^\d+$/.test(aId);
    const bIsNum = /^\d+$/.test(bId);

    if (aIsNum && bIsNum) {
      const aNum = parseInt(aId, 10);
      const bNum = parseInt(bId, 10);
      if (aNum !== bNum) return aNum - bNum;
    } else if (aIsNum !== bIsNum) {
      return aIsNum ? -1 : 1;
    } else {
      if (aId < bId) return -1;
      if (aId > bId) return 1;
    }
  }

  return aIds.length - bIds.length;
}
