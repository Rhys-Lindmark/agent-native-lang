'use strict';

const fs = require('fs');

function readStdin() {
  try {
    return fs.readFileSync(0, 'utf8');
  } catch (e) {
    return '';
  }
}

function parseVersion(line) {
  // MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
  // No spaces, exactly.
  const re = /^([0-9]+)\.([0-9]+)\.([0-9]+)(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$/;
  const m = re.exec(line);
  if (!m) return null;

  const majorStr = m[1];
  const minorStr = m[2];
  const patchStr = m[3];

  // No leading zero unless the number is exactly "0"
  function validNumericNoLeadingZero(s) {
    if (s.length > 1 && s[0] === '0') return false;
    return true;
  }
  if (!validNumericNoLeadingZero(majorStr)) return null;
  if (!validNumericNoLeadingZero(minorStr)) return null;
  if (!validNumericNoLeadingZero(patchStr)) return null;

  const prereleaseStr = m[4]; // may be undefined
  const buildStr = m[5]; // may be undefined

  let prerelease = null;
  if (prereleaseStr !== undefined) {
    const ids = prereleaseStr.split('.');
    for (const id of ids) {
      if (id.length === 0) return null;
      // identifier made only of digits must not have leading zero
      if (/^[0-9]+$/.test(id)) {
        if (id.length > 1 && id[0] === '0') return null;
      }
    }
    prerelease = ids;
  }

  if (buildStr !== undefined) {
    const ids = buildStr.split('.');
    for (const id of ids) {
      if (id.length === 0) return null;
    }
  }

  return {
    major: BigInt(majorStr),
    minor: BigInt(minorStr),
    patch: BigInt(patchStr),
    prerelease: prerelease,
    line: line,
  };
}

function comparePrerelease(a, b) {
  // both non-null arrays
  const len = Math.min(a.length, b.length);
  for (let i = 0; i < len; i++) {
    const x = a[i];
    const y = b[i];
    const xNum = /^[0-9]+$/.test(x);
    const yNum = /^[0-9]+$/.test(y);
    if (xNum && yNum) {
      const xv = BigInt(x);
      const yv = BigInt(y);
      if (xv < yv) return -1;
      if (xv > yv) return 1;
    } else if (xNum && !yNum) {
      return -1;
    } else if (!xNum && yNum) {
      return 1;
    } else {
      if (x < y) return -1;
      if (x > y) return 1;
    }
  }
  if (a.length < b.length) return -1;
  if (a.length > b.length) return 1;
  return 0;
}

function compareVersions(a, b) {
  if (a.major < b.major) return -1;
  if (a.major > b.major) return 1;
  if (a.minor < b.minor) return -1;
  if (a.minor > b.minor) return 1;
  if (a.patch < b.patch) return -1;
  if (a.patch > b.patch) return 1;

  // major.minor.patch equal
  if (a.prerelease === null && b.prerelease === null) return 0;
  if (a.prerelease === null) return 1; // a has no prerelease => higher
  if (b.prerelease === null) return -1;
  return comparePrerelease(a.prerelease, b.prerelease);
}

function main() {
  const input = readStdin();
  const rawLines = input.split('\n');
  // Remove a possible trailing empty line from final newline, but careful:
  // empty lines are skipped anyway, so we can just filter.
  const valid = [];
  let invalidCount = 0;
  let order = 0;

  for (const raw of rawLines) {
    // Remove trailing \r if present (Windows line endings)
    let line = raw;
    if (line.endsWith('\r')) line = line.slice(0, -1);
    if (line.length === 0) continue; // skip empty lines

    const parsed = parseVersion(line);
    if (parsed === null) {
      invalidCount++;
    } else {
      parsed.order = order++;
      valid.push(parsed);
    }
  }

  valid.sort((a, b) => {
    const c = compareVersions(a, b);
    if (c !== 0) return c;
    return a.order - b.order;
  });

  const outputLines = valid.map(v => v.line);
  outputLines.push('invalid ' + invalidCount);
  process.stdout.write(outputLines.join('\n') + '\n');
}

try {
  main();
} catch (e) {
  // Always exit 0
}
process.exit(0);
