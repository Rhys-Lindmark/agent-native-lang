'use strict';

const fs = require('fs');

function main() {
  let data;
  try {
    data = fs.readFileSync(0, 'utf8');
  } catch (e) {
    process.stdout.write('ERR\n');
    return;
  }

  const lines = data.split('\n');
  // Remove a trailing empty element caused by final newline, but keep empty lines as invalid-skipped
  // We'll just process each line; empty lines (after stripping \r) are skipped.

  const valid = [];
  let invalidCount = 0;

  const numRe = /^(0|[1-9][0-9]*)$/;
  const identRe = /^[0-9A-Za-z-]+$/;

  function parseVersion(line) {
    // Split off build
    let rest = line;
    let build = null;
    const plusIdx = rest.indexOf('+');
    if (plusIdx !== -1) {
      build = rest.slice(plusIdx + 1);
      rest = rest.slice(0, plusIdx);
      // build must be non-empty and valid identifiers
      if (build.length === 0) return null;
      const buildParts = build.split('.');
      for (const p of buildParts) {
        if (!identRe.test(p)) return null;
      }
    }

    // Split off prerelease
    let prerelease = null;
    const dashIdx = rest.indexOf('-');
    let core;
    if (dashIdx !== -1) {
      prerelease = rest.slice(dashIdx + 1);
      core = rest.slice(0, dashIdx);
      if (prerelease.length === 0) return null;
      const preParts = prerelease.split('.');
      for (const p of preParts) {
        if (!identRe.test(p)) return null;
        if (/^[0-9]+$/.test(p)) {
          if (p.length > 1 && p[0] === '0') return null;
        }
      }
    } else {
      core = rest;
    }

    const coreParts = core.split('.');
    if (coreParts.length !== 3) return null;
    for (const p of coreParts) {
      if (!numRe.test(p)) return null;
      if (p.length > 30) return null;
    }

    return {
      major: coreParts[0],
      minor: coreParts[1],
      patch: coreParts[2],
      prerelease: prerelease === null ? null : prerelease.split('.'),
      original: line
    };
  }

  for (let raw of lines) {
    // Strip trailing \r for Windows-style line endings
    if (raw.endsWith('\r')) raw = raw.slice(0, -1);
    if (raw.length === 0) continue;
    const v = parseVersion(raw);
    if (v === null) {
      invalidCount++;
    } else {
      valid.push(v);
    }
  }

  // Compare big integer strings numerically
  function cmpNumStr(a, b) {
    if (a.length !== b.length) return a.length < b.length ? -1 : 1;
    if (a === b) return 0;
    return a < b ? -1 : 1;
  }

  function cmpIdent(a, b) {
    const aNum = /^[0-9]+$/.test(a);
    const bNum = /^[0-9]+$/.test(b);
    if (aNum && bNum) {
      return cmpNumStr(a, b);
    }
    if (aNum && !bNum) return -1;
    if (!aNum && bNum) return 1;
    if (a === b) return 0;
    return a < b ? -1 : 1;
  }

  function cmpPrerelease(a, b) {
    // a, b are arrays or null
    if (a === null && b === null) return 0;
    if (a === null) return 1; // no prerelease is higher
    if (b === null) return -1;
    const len = Math.min(a.length, b.length);
    for (let i = 0; i < len; i++) {
      const c = cmpIdent(a[i], b[i]);
      if (c !== 0) return c;
    }
    if (a.length === b.length) return 0;
    return a.length < b.length ? -1 : 1;
  }

  function cmpVersion(a, b) {
    let c = cmpNumStr(a.major, b.major);
    if (c !== 0) return c;
    c = cmpNumStr(a.minor, b.minor);
    if (c !== 0) return c;
    c = cmpNumStr(a.patch, b.patch);
    if (c !== 0) return c;
    return cmpPrerelease(a.prerelease, b.prerelease);
  }

  // Stable sort (Array.prototype.sort is stable in Node 22)
  valid.sort(cmpVersion);

  const out = [];
  for (const v of valid) out.push(v.original);
  out.push('invalid ' + invalidCount);
  process.stdout.write(out.join('\n') + '\n');
}

main();
