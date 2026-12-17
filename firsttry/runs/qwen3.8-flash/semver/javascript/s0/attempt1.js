const fs = require('fs');

function readStdin() {
  return new Promise((resolve, reject) => {
    let data = '';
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

function isValidNumber(s) {
  // Must be a decimal integer with no leading zero (0 itself is fine).
  if (!/^\d+$/.test(s)) return false;
  if (s.length > 1 && s[0] === '0') return false;
  return true;
}

function parseVersion(line) {
  // Format: MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
  // We need to split carefully.
  
  // First, check for build metadata (+)
  let remaining = line;
  let build = null;
  const plusIndex = remaining.indexOf('+');
  if (plusIndex !== -1) {
    build = remaining.substring(plusIndex + 1);
    remaining = remaining.substring(0, plusIndex);
    // Validate build: one or more identifiers separated by ., each non-empty run of [0-9A-Za-z-]
    if (build.length === 0) return null;
    const buildParts = build.split('.');
    for (const part of buildParts) {
      if (part.length === 0) return null;
      if (!/^[0-9A-Za-z-]+$/.test(part)) return null;
    }
  }
  
  // Now remaining should be MAJOR.MINOR.PATCH[-PRERELEASE]
  // Check for prerelease (-)
  let prerelease = null;
  const dashIndex = remaining.lastIndexOf('-');
  if (dashIndex !== -1) {
    prerelease = remaining.substring(dashIndex + 1);
    remaining = remaining.substring(0, dashIndex);
    // Validate prerelease: one or more identifiers separated by ., each non-empty run of [0-9A-Za-z-]
    // Numeric identifiers must not have leading zeros
    if (prerelease.length === 0) return null;
    const preParts = prerelease.split('.');
    for (const part of preParts) {
      if (part.length === 0) return null;
      if (!/^[0-9A-Za-z-]+$/.test(part)) return null;
      // If it's all digits, check for leading zero
      if (/^\d+$/.test(part)) {
        if (part.length > 1 && part[0] === '0') return null;
      }
    }
  }
  
  // Now remaining should be MAJOR.MINOR.PATCH
  const coreParts = remaining.split('.');
  if (coreParts.length !== 3) return null;
  
  const [majorStr, minorStr, patchStr] = coreParts;
  
  if (!isValidNumber(majorStr)) return null;
  if (!isValidNumber(minorStr)) return null;
  if (!isValidNumber(patchStr)) return null;
  
  // Convert to BigInt for numeric comparison
  const major = BigInt(majorStr);
  const minor = BigInt(minorStr);
  const patch = BigInt(patchStr);
  
  let prereleaseIds = null;
  if (prerelease !== null) {
    prereleaseIds = prerelease.split('.').map(id => {
      if (/^\d+$/.test(id)) {
        return { type: 'numeric', value: BigInt(id), raw: id };
      } else {
        return { type: 'alpha', value: id, raw: id };
      }
    });
  }
  
  return {
    original: line,
    major,
    minor,
    patch,
    prerelease: prereleaseIds, // null means no prerelease
    build
  };
}

function compareVersions(a, b) {
  // Compare MAJOR, MINOR, PATCH numerically
  if (a.major !== b.major) {
    return a.major < b.major ? -1 : 1;
  }
  if (a.minor !== b.minor) {
    return a.minor < b.minor ? -1 : 1;
  }
  if (a.patch !== b.patch) {
    return a.patch < b.patch ? -1 : 1;
  }
  
  // Precedence rule: version without prerelease has higher precedence than version with prerelease
  if (a.prerelease === null && b.prerelease === null) {
    return 0;
  }
  if (a.prerelease === null) {
    return 1; // a has no prerelease, so a > b
  }
  if (b.prerelease === null) {
    return -1; // b has no prerelease, so a < b
  }
  
  // Both have prerelease, compare identifier by identifier
  const lenA = a.prerelease.length;
  const lenB = b.prerelease.length;
  const minLen = Math.min(lenA, lenB);
  
  for (let i = 0; i < minLen; i++) {
    const idA = a.prerelease[i];
    const idB = b.prerelease[i];
    
    if (idA.type === 'numeric' && idB.type === 'numeric') {
      if (idA.value !== idB.value) {
        return idA.value < idB.value ? -1 : 1;
      }
    } else if (idA.type === 'numeric') {
      // numeric < alpha
      return -1;
    } else if (idB.type === 'numeric') {
      // alpha > numeric
      return 1;
    } else {
      // both alpha, compare by ASCII order
      if (idA.value < idB.value) return -1;
      if (idA.value > idB.value) return 1;
    }
  }
  
  // All shared identifiers are equal, fewer identifiers is lower
  if (lenA < lenB) return -1;
  if (lenA > lenB) return 1;
  
  return 0;
}

async function main() {
  try {
    const input = await readStdin();
    const lines = input.split(/\r?\n/);
    
    const validVersions = [];
    let invalidCount = 0;
    
    for (const line of lines) {
      // Skip empty lines
      if (line === '') continue;
      
      const parsed = parseVersion(line);
      if (parsed === null) {
        invalidCount++;
      } else {
        validVersions.push(parsed);
      }
    }
    
    // Stable sort using the original index to preserve order for equal precedence
    const indexed = validVersions.map((v, idx) => ({ v, idx }));
    indexed.sort((a, b) => {
      const cmp = compareVersions(a.v, b.v);
      if (cmp !== 0) return cmp;
      return a.idx - b.idx; // stable sort
    });
    
    const sortedValid = indexed.map(item => item.v.original);
    
    const outputLines = [...sortedValid, `invalid ${invalidCount}`];
    console.log(outputLines.join('\n'));
    
  } catch (e) {
    console.error(e);
    process.exit(0);
  }
}

main().then(() => {
  process.exit(0);
}).catch(() => {
  process.exit(0);
});
