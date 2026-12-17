// deno run --allow-stdin semver_sort.ts < input.txt

interface Version {
  original: string;
  major: bigint;
  minor: bigint;
  patch: bigint;
  prerelease: string[] | null;
  index: number;
}

function isValidNumeric(s: string): boolean {
  if (s.length === 0) return false;
  if (s[0] === '0' && s.length > 1) return false;
  for (const c of s) {
    if (c < '0' || c > '9') return false;
  }
  return true;
}

function isValidIdentifier(s: string): boolean {
  if (s.length === 0) return false;
  for (const c of s) {
    if (!(c >= '0' && c <= '9') && !(c >= 'A' && c <= 'Z') && !(c >= 'a' && c <= 'z') && c !== '-') {
      return false;
    }
  }
  return true;
}

function isValidPrereleaseIdent(s: string): boolean {
  if (!isValidIdentifier(s)) return false;
  // if all digits, no leading zero unless "0"
  let allDigits = true;
  for (const c of s) {
    if (c < '0' || c > '9') { allDigits = false; break; }
  }
  if (allDigits && s.length > 1 && s[0] === '0') return false;
  return true;
}

function parseVersion(line: string): Version | null {
  // MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
  // Find build separator
  let rest = line;
  let build: string | null = null;
  const plusIdx = rest.indexOf('+');
  if (plusIdx !== -1) {
    build = rest.slice(plusIdx + 1);
    rest = rest.slice(0, plusIdx);
    // build must be valid: one or more identifiers separated by '.'
    const parts = build.split('.');
    for (const p of parts) {
      if (!isValidIdentifier(p)) return null;
    }
  }
  // Now rest is MAJOR.MINOR.PATCH[-PRERELEASE]
  let prerelease: string[] | null = null;
  const dashIdx = rest.indexOf('-');
  let core = rest;
  if (dashIdx !== -1) {
    core = rest.slice(0, dashIdx);
    const pre = rest.slice(dashIdx + 1);
    const parts = pre.split('.');
    for (const p of parts) {
      if (!isValidPrereleaseIdent(p)) return null;
    }
    prerelease = parts;
  }
  // core = MAJOR.MINOR.PATCH
  const coreParts = core.split('.');
  if (coreParts.length !== 3) return null;
  for (const p of coreParts) {
    if (!isValidNumeric(p)) return null;
  }
  // Length check: up to 30 digits
  for (const p of coreParts) {
    if (p.length > 30) return null;
  }
  return {
    original: line,
    major: BigInt(coreParts[0]),
    minor: BigInt(coreParts[1]),
    patch: BigInt(coreParts[2]),
    prerelease,
    index: 0,
  };
}

function comparePrerelease(a: string[], b: string[]): number {
  const len = Math.min(a.length, b.length);
  for (let i = 0; i < len; i++) {
    const x = a[i];
    const y = b[i];
    const xNum = /^[0-9]+$/.test(x);
    const yNum = /^[0-9]+$/.test(y);
    if (xNum && yNum) {
      const xn = BigInt(x);
      const yn = BigInt(y);
      if (xn < yn) return -1;
      if (xn > yn) return 1;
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

function compareVersions(a: Version, b: Version): number {
  if (a.major < b.major) return -1;
  if (a.major > b.major) return 1;
  if (a.minor < b.minor) return -1;
  if (a.minor > b.minor) return 1;
  if (a.patch < b.patch) return -1;
  if (a.patch > b.patch) return 1;
  // prerelease
  if (a.prerelease === null && b.prerelease === null) return 0;
  if (a.prerelease === null) return 1;
  if (b.prerelease === null) return -1;
  return comparePrerelease(a.prerelease, b.prerelease);
}

async function main() {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(1 << 16);
  let input = "";
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    input += decoder.decode(buf.subarray(0, n), { stream: true });
  }
  input += decoder.decode();
  const lines = input.split('\n');
  const valid: Version[] = [];
  let invalidCount = 0;
  let idx = 0;
  for (let line of lines) {
    if (line.endsWith('\r')) line = line.slice(0, -1);
    if (line === '') continue;
    const v = parseVersion(line);
    if (v === null) {
      invalidCount++;
    } else {
      v.index = idx++;
      valid.push(v);
    }
  }
  valid.sort((a, b) => {
    const c = compareVersions(a, b);
    if (c !== 0) return c;
    return a.index - b.index;
  });
  const out: string[] = [];
  for (const v of valid) out.push(v.original);
  out.push(`invalid ${invalidCount}`);
  await Deno.stdout.write(new TextEncoder().encode(out.join('\n') + '\n'));
}

await main();
