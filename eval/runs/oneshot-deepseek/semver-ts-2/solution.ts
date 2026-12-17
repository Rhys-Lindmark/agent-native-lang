// deno run --allow-read semver_sort.ts

function isValidNumber(s: string): boolean {
  if (!/^\d+$/.test(s)) return false;
  if (s.length > 1 && s[0] === "0") return false;
  if (s.length > 30) return false;
  return true;
}

function isValidIdentifier(s: string, allowLeadingZeros: boolean): boolean {
  if (s.length === 0) return false;
  if (!/^[0-9A-Za-z-]+$/.test(s)) return false;
  if (!allowLeadingZeros && /^\d+$/.test(s)) {
    if (s.length > 1 && s[0] === "0") return false;
  }
  return true;
}

interface ParsedVersion {
  major: string;
  minor: string;
  patch: string;
  prerelease: string[] | null;
  build: string[] | null;
  raw: string;
}

function parseVersion(line: string): ParsedVersion | null {
  // MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
  // Find build part first
  let rest = line;
  let build: string[] | null = null;

  const plusIdx = rest.indexOf("+");
  if (plusIdx !== -1) {
    const buildStr = rest.slice(plusIdx + 1);
    rest = rest.slice(0, plusIdx);
    const parts = buildStr.split(".");
    for (const p of parts) {
      if (!isValidIdentifier(p, true)) return null;
    }
    build = parts;
  }

  let prerelease: string[] | null = null;
  const dashIdx = rest.indexOf("-");
  if (dashIdx !== -1) {
    const preStr = rest.slice(dashIdx + 1);
    rest = rest.slice(0, dashIdx);
    const parts = preStr.split(".");
    for (const p of parts) {
      if (!isValidIdentifier(p, false)) return null;
    }
    prerelease = parts;
  }

  const coreParts = rest.split(".");
  if (coreParts.length !== 3) return null;
  for (const p of coreParts) {
    if (!isValidNumber(p)) return null;
  }

  return {
    major: coreParts[0],
    minor: coreParts[1],
    patch: coreParts[2],
    prerelease,
    build,
    raw: line,
  };
}

function compareNumericStrings(a: string, b: string): number {
  if (a.length !== b.length) return a.length - b.length;
  if (a < b) return -1;
  if (a > b) return 1;
  return 0;
}

function comparePrereleaseIds(a: string, b: string): number {
  const aNum = /^\d+$/.test(a);
  const bNum = /^\d+$/.test(b);
  if (aNum && bNum) {
    return compareNumericStrings(a, b);
  }
  if (aNum && !bNum) return -1;
  if (!aNum && bNum) return 1;
  if (a < b) return -1;
  if (a > b) return 1;
  return 0;
}

function compareVersions(a: ParsedVersion, b: ParsedVersion): number {
  let c = compareNumericStrings(a.major, b.major);
  if (c !== 0) return c;
  c = compareNumericStrings(a.minor, b.minor);
  if (c !== 0) return c;
  c = compareNumericStrings(a.patch, b.patch);
  if (c !== 0) return c;

  if (a.prerelease === null && b.prerelease === null) return 0;
  if (a.prerelease === null) return 1;
  if (b.prerelease === null) return -1;

  const aPre = a.prerelease;
  const bPre = b.prerelease;
  const len = Math.min(aPre.length, bPre.length);
  for (let i = 0; i < len; i++) {
    const c2 = comparePrereleaseIds(aPre[i], bPre[i]);
    if (c2 !== 0) return c2;
  }
  return aPre.length - bPre.length;
}

function main(): void {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(1 << 20);
  let input = "";
  while (true) {
    const n = Deno.stdin.readSync(buf);
    if (n === null) break;
    input += decoder.decode(buf.subarray(0, n));
  }
  // In case readSync isn't available, fall back. But Deno 2 supports readSync on stdin.
  // Actually, use a safer approach: read all via readAll.
  // We'll keep it simple with readAllSync.

  const lines = input.split("\n");

  const valid: ParsedVersion[] = [];
  let invalidCount = 0;

  for (let raw of lines) {
    // Strip trailing \r for Windows-style line endings
    if (raw.endsWith("\r")) raw = raw.slice(0, -1);
    if (raw === "") continue;
    const parsed = parseVersion(raw);
    if (parsed === null) {
      invalidCount++;
    } else {
      valid.push(parsed);
    }
  }

  // Stable sort
  const indexed = valid.map((v, i) => ({ v, i }));
  indexed.sort((x, y) => {
    const c = compareVersions(x.v, y.v);
    if (c !== 0) return c;
    return x.i - y.i;
  });

  const outParts: string[] = [];
  for (const { v } of indexed) {
    outParts.push(v.raw);
  }
  outParts.push(`invalid ${invalidCount}`);

  const encoder = new TextEncoder();
  Deno.stdout.writeSync(encoder.encode(outParts.join("\n") + "\n"));
}

main();
