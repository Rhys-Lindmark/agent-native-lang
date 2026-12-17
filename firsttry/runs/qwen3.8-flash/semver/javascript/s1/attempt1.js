'use strict';

const fs = require('fs');

function readStdin() {
  return new Promise((resolve, reject) => {
    let data = '';
    process.stdin.setEncoding('utf8');
    process.stdin.on('data', chunk => {
      data += chunk;
    });
    process.stdin.on('end', () => {
      resolve(data);
    });
    process.stdin.on('error', err => {
      reject(err);
    });
  });
}

// Check if a string is a valid decimal integer with no leading zeros (except "0" itself), up to 30 digits.
function isValidNumericComponent(s) {
  if (!/^\d+$/.test(s)) return false;
  if (s.length > 30) return false;
  // No leading zero unless the number is exactly "0"
  if (s.length > 1 && s[0] === '0') return false;
  return true;
}

// Parse a prerelease or build identifier list. Returns array of identifiers or null if invalid.
function parseIdentifiers(str, allowLeadingZerosForNumeric) {
  if (str === '') return null;
  const parts = str.split('.');
  for (const part of parts) {
    if (part === '') return null;
    // Each identifier must be non-empty run of [0-9A-Za-z-]
    if (!/^[0-9A-Za-z-]+$/.test(part)) return null;
    // If it's all digits, check leading zero rule
    if (/^\d+$/.test(part)) {
      if (!allowLeadingZerosForNumeric) {
        // Prerelease: numeric identifiers must not have leading zeros (except "0")
        if (part.length > 1 && part[0] === '0') return null;
      }
      // Build: leading zeros allowed, so nothing extra to check
    }
  }
  return parts;
}

// Validate and parse a version string. Returns an object { major, minor, patch, prerelease, build } or null if invalid.
function parseVersion(line) {
  // Must match MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
  // We'll do manual parsing to handle edge cases properly.
  
  // First, split off build metadata if present
  let rest = line;
  let buildStr = null;
  const plusIndex = rest.indexOf('+');
  if (plusIndex !== -1) {
    buildStr = rest.substring(plusIndex + 1);
    rest = rest.substring(0, plusIndex);
    // There should be only one '+'
    if (rest.includes('+')) return null;
  }
  
  // Now split off prerelease if present
  let preReleaseStr = null;
  const dashIndex = rest.indexOf('-');
  if (dashIndex !== -1) {
    // Find the first '-' that separates core from prerelease.
    // But note: MAJOR.MINOR.PATCH could contain dashes? No, they are numeric.
    // The format is MAJOR.MINOR.PATCH where each is numeric, then optionally -PRERELEASE.
    // So we need to find the position after the third dot.
    
    // Let's find the three dots first.
    let pos = 0;
    let dotCount = 0;
    let positions = [];
    for (let i = 0; i < rest.length; i++) {
      if (rest[i] === '.') {
        dotCount++;
        positions.push(i);
        if (dotCount === 3) break;
      }
    }
    if (dotCount < 2) return null; // Need at least two dots for MAJOR.MINOR.PATCH
    
    // Actually, let me rethink. The core version is MAJOR.MINOR.PATCH which has exactly two dots separating them.
    // Then optionally -PRERELEASE. So the structure before any '+' is:
    // MAJOR '.' MINOR '.' PATCH ('-' PRERELEASE)?
    
    // Let's split more carefully.
    // Find the last dot that separates PATCH from anything after? No.
    
    // Better approach: use regex to validate the overall structure first.
    // ^(\d+)\.(\d+)\.(\d+)(-(.*))?(\+(.*))?$
    // But we need to ensure no leading zeros in major/minor/patch and prerelease rules.
    
    // Let me restart with a cleaner approach using regex for initial splitting.
    return null; // Will replace this function entirely below
  }
  
  return null; // Placeholder
}

// Cleaner implementation:
function parseVersionClean(line) {
  // Try to match the general pattern
  const m = line.match(/^([0-9]+)\.([0-9]+)\.([0-9]+)(?:-([^+]*))?(?:\+(.*))?$/);
  if (!m) return null;
  
  const [, majorStr, minorStr, patchStr, preReleaseStr, buildStr] = m;
  
  // Validate major, minor, patch: decimal integers, no leading zeros (unless "0"), up to 30 digits
  if (!isValidNumericComponent(majorStr)) return null;
  if (!isValidNumericComponent(minorStr)) return null;
  if (!isValidNumericComponent(patchStr)) return null;
  
  // Parse prerelease if present
  let prerelease = null;
  if (preReleaseStr !== undefined && preReleaseStr !== '') {
    prerelease = parseIdentifiers(preReleaseStr, false);
    if (prerelease === null) return null;
  } else if (preReleaseStr === '' && line.includes('-')) {
    // Empty prerelease section like "1.0.0-" is invalid because identifiers must be non-empty
    return null;
  }
  
  // Parse build if present
  let build = null;
  if (buildStr !== undefined && buildStr !== '') {
    build = parseIdentifiers(buildStr, true);
    if (build === null) return null;
  } else if (buildStr === '' && line.includes('+')) {
    // Empty build section like "1.0.0+" is invalid
    return null;
  }
  
  // Additional check: if there was a '-' in the original line but no prerelease content, it's caught above.
  // Also need to make sure that if preReleaseStr is undefined, there was no '-'.
  // And if buildStr is undefined, there was no '+'.
  
  // One more edge case: what about lines like "1.0.0-alpha+build"? That should work.
  // What about "1.0.0+build-alpha"? The '+' comes after optional prerelease. Our regex handles this.
  
  return {
    major: BigInt(majorStr),
    minor: BigInt(minorStr),
    patch: BigInt(patchStr),
    prerelease: prerelease, // null means no prerelease, otherwise array of strings
    build: build,
    original: line
  };
}

function comparePrerelease(a, b) {
  // a and b are arrays of identifier strings, or one/both may be null (no prerelease)
  // No prerelease is higher than any prerelease
  if (a === null && b === null) return 0;
  if (a === null) return 1; // a has no prerelease, b does -> a is higher
  if (b === null) return -1; // a has prerelease, b doesn't -> a is lower
  
  // Compare identifier by identifier
  const minLen = Math.min(a.length, b.length);
  for (let i = 0; i < minLen; i++) {
    const ai = a[i];
    const bi = b[i];
    
    const aiIsNum = /^\d+$/.test(ai);
    const biIsNum = /^\d+$/.test(bi);
    
    if (aiIsNum && biIsNum) {
      // Compare numerically
      const cmp = compareBigIntStrings(ai, bi);
      if (cmp !== 0) return cmp;
    } else if (aiIsNum) {
      // Numeric identifier is lower than non-numeric
      return -1;
    } else if (biIsNum) {
      return 1;
    } else {
      // Both non-numeric: compare ASCII order
      if (ai < bi) return -1;
      if (ai > bi) return 1;
    }
  }
  
  // All shared identifiers equal; fewer identifiers is lower
  if (a.length < b.length) return -1;
  if (a.length > b.length) return 1;
  return 0;
}

function compareBigIntStrings(a, b) {
  // Compare two decimal strings as numbers without converting to BigInt for performance (though BigInt is fine too)
  // Remove leading zeros? They shouldn't have leading zeros per validation, but just in case.
  // Since we validated no leading zeros for prerelease numeric identifiers, we can compare length first.
  if (a.length !== b.length) {
    return a.length < b.length ? -1 : 1;
  }
  if (a < b) return -1;
  if (a > b) return 1;
  return 0;
}

function compareVersions(v1, v2) {
  // Compare major, minor, patch numerically
  if (v1.major < v2.major) return -1;
  if (v1.major > v2.major) return 1;
  if (v1.minor < v2.minor) return -1;
  if (v1.minor > v2.minor) return 1;
  if (v1.patch < v2.patch) return -1;
  if (v1.patch > v2.patch) return 1;
  
  // Same core version, compare prerelease
  return comparePrerelease(v1.prerelease, v2.prerelease);
}

async function main() {
  try {
    const input = await readStdin();
    const lines = input.split('\n');
    
    const validVersions = [];
    let invalidCount = 0;
    
    for (const line of lines) {
      // Skip empty lines
      if (line === '') continue;
      
      // Trim trailing \r if present (Windows line endings)
      const trimmedLine = line.endsWith('\r') ? line.slice(0, -1) : line;
      
      // Empty after trimming CR? Still skip
      if (trimmedLine === '') continue;
      
      const parsed = parseVersionClean(trimmedLine);
      if (parsed === null) {
        invalidCount++;
      } else {
        validVersions.push(parsed);
      }
    }
    
    // Stable sort by precedence
    // Use index to maintain input order for equal precedence
    const indexed = validVersions.map((v, idx) => ({ v, idx }));
    indexed.sort((a, b) => {
      const cmp = compareVersions(a.v, b.v);
      if (cmp !== 0) return cmp;
      return a.idx - b.idx;
    });
    
    const outputLines = indexed.map(item => item.v.original);
    outputLines.push(`invalid ${invalidCount}`);
    
    console.log(outputLines.join('\n'));
  } catch (e) {
    console.log('ERR');
  }
  
  process.exit(0);
}

main();
