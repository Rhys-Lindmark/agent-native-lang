// deno run --allow-stdin semver_sort.ts

interface Version {
  original: string;
  major: bigint;
  minor: bigint;
  patch: bigint;
  prerelease: string[] | null; // null means no prerelease
  build: string | null;
}

const NUMERIC_IDENTIFIER = /^[0-9]+$/;
const IDENTIFIER_CHARS = /^[0-9A-Za-z-]+$/;

function parseVersion(line: string): Version | null {
  // MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
  // Split off build first
  let rest = line;
  let build: string | null = null;
  const plusIdx = rest.indexOf("+");
  if (plusIdx !== -1) {
    build = rest.slice(plusIdx + 1);
    rest = rest.slice(0, plusIdx);
    if (!isValidBuild(build)) return null;
  }

  let prerelease: string[] | null = null;
  const dashIdx = rest.indexOf("-");
  if (dashIdx !== -1) {
    const pre = rest.slice(dashIdx + 1);
    rest = rest.slice(0, dashIdx);
    const ids = pre.split(".");
    for (const id of ids) {
      if (!isValidPrereleaseIdentifier(id)) return null;
    }
    prerelease = ids;
  }

  const parts = rest.split(".");
  if (parts.length !== 3) return null;
  const [majorStr, minorStr, patchStr] = parts;

  if (!isValidNumeric(majorStr)) return null;
  if (!isValidNumeric(minorStr)) return null;
  if (!isValidNumeric(patchStr)) return null;

  return {
    original: line,
    major: BigInt(majorStr),
    minor: BigInt(minorStr),
    patch: BigInt(patchStr),
    prerelease,
    build,
  };
}

function isValidNumeric(s: string): boolean {
  if (s.length === 0 || s.length > 30) return false;
  if (!/^[0-9]+$/.test(s)) return false;
  if (s.length > 1 && s[0] === "0") return false;
  return true;
}

function isValidPrereleaseIdentifier(id: string): boolean {
  if (id.length === 0) return false;
  if (!IDENTIFIER_CHARS.test(id)) return false;
  if (NUMERIC_IDENTIFIER.test(id)) {
    if (id.length > 1 && id[0] === "0") return false;
  }
  return true;
}

function isValidBuild(build: string): boolean {
  if (build.length === 0) return false;
  const ids = build.split(".");
  for (const id of ids) {
    if (id.length === 0) return false;
    if (!IDENTIFIER_CHARS.test(id)) return false;
  }
  return true;
}

function comparePrerelease(a: string[] | null, b: string[] | null): number {
  if (a === null && b === null) return 0;
  if (a === null) return 1; // no prerelease > prerelease
  if (b === null) return -1;

  const len = Math.min(a.length, b.length);
  for (let i = 0; i < len; i++) {
    const c = compareIdentifier(a[i], b[i]);
    if (c !== 0) return c;
  }
  if (a.length < b.length) return -1;
  if (a.length > b.length) return 1;
  return 0;
}

function compareIdentifier(a: string, b: string): number {
  const aNum = NUMERIC_IDENTIFIER.test(a);
  const bNum = NUMERIC_IDENTIFIER.test(b);
  if (aNum && bNum) {
    const aBig = BigInt(a);
    const bBig = BigInt(b);
    if (aBig < bBig) return -1;
    if (aBig > bBig) return 1;
    return 0;
  }
  if (aNum && !bNum) return -1;
  if (!aNum && bNum) return 1;
  // Both non-numeric: ASCII order
  if (a < b) return -1;
  if (a > b) return 1;
  return 0;
}

function compareVersions(a: Version, b: Version): number {
  if (a.major !== b.major) return a.major < b.major ? -1 : 1;
  if (a.minor !== b.minor) return a.minor < b.minor ? -1 : 1;
  if (a.patch !== b.patch) return a.patch < b.patch ? -1 : 1;
  return comparePrerelease(a.prerelease, b.prerelease);
}

function main(): void {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(65536);
  let input = "";
  while (true) {
    const n = Deno.stdin.readSync(buf);
    if (n === null) break;
    input += decoder.decode(buf.subarray(0, n), { stream: true });
  }
  input += decoder.decode();

  const lines = input.split("\n");
  // Remove trailing \r for each line (handle CRLF)
  const cleaned = lines.map((l) => (l.endsWith("\r") ? l.slice(0, -1) : l));

  const valid: Version[] = [];
  let invalidCount = 0;

  for (const line of cleaned) {
    if (line.length === 0) continue;
    const v = parseVersion(line);
    if (v === null) {
      invalidCount++;
    } else {
      valid.push(v);
    }
  }

  // Stable sort by precedence
  const indexed = valid.map((v, i) => ({ v, i }));
  indexed.sort((x, y) => {
    const c = compareVersions(x.v, y.v);
    if (c !== 0) return c;
    return x.i - y.i;
  });

  const out: string[] = [];
  for (const { v } of indexed) {
    out.push(v.original);
  }
  out.push(`invalid ${invalidCount}`);

  const encoder = new TextEncoder();
  const result = out.join("\n") + "\n";
  Deno.stdout.writeSync(encoder.encode(result));
}

main();
