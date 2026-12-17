// Read all stdin, split into lines, keep only non-empty lines.
const raw = await new Response(Deno.stdin.readable).text();
const lines = raw.split("\n").filter((line) => line.length > 0);

type ParsedVersion = {
  original: string;
  major: bigint;
  minor: bigint;
  patch: bigint;
  prerelease: string[] | null; // null means no prerelease
};

function isNumericIdentifier(s: string): boolean {
  return /^[0-9]+$/.test(s);
}

function isValidNumericPart(s: string): boolean {
  if (!/^[0-9]+$/.test(s)) return false;
  if (s.length > 1 && s[0] === "0") return false;
  if (s.length > 30) return false;
  return true;
}

function isValidIdentifier(s: string, isPrerelease: boolean): boolean {
  if (s.length === 0) return false;
  if (!/^[0-9A-Za-z-]+$/.test(s)) return false;
  if (isPrerelease && isNumericIdentifier(s)) {
    if (s.length > 1 && s[0] === "0") return false;
  }
  return true;
}

function parseVersion(line: string): ParsedVersion | null {
  // Split off build metadata
  let core = line;
  let build: string | null = null;
  const plusIdx = line.indexOf("+");
  if (plusIdx !== -1) {
    core = line.slice(0, plusIdx);
    build = line.slice(plusIdx + 1);
    if (build.length === 0) return null;
    const buildIds = build.split(".");
    for (const id of buildIds) {
      if (!isValidIdentifier(id, false)) return null;
    }
  }

  // Split off prerelease
  let main = core;
  let prerelease: string[] | null = null;
  const dashIdx = core.indexOf("-");
  if (dashIdx !== -1) {
    main = core.slice(0, dashIdx);
    const preStr = core.slice(dashIdx + 1);
    if (preStr.length === 0) return null;
    const preIds = preStr.split(".");
    for (const id of preIds) {
      if (!isValidIdentifier(id, true)) return null;
    }
    prerelease = preIds;
  }

  // Parse main: MAJOR.MINOR.PATCH
  const parts = main.split(".");
  if (parts.length !== 3) return null;
  for (const p of parts) {
    if (!isValidNumericPart(p)) return null;
  }
  return {
    original: line,
    major: BigInt(parts[0]),
    minor: BigInt(parts[1]),
    patch: BigInt(parts[2]),
    prerelease,
  };
}

function comparePrerelease(a: string[] | null, b: string[] | null): number {
  if (a === null && b === null) return 0;
  if (a === null) return 1; // no prerelease > prerelease
  if (b === null) return -1;
  const len = Math.min(a.length, b.length);
  for (let i = 0; i < len; i++) {
    const x = a[i];
    const y = b[i];
    const xNum = isNumericIdentifier(x);
    const yNum = isNumericIdentifier(y);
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

function compareVersions(a: ParsedVersion, b: ParsedVersion): number {
  if (a.major < b.major) return -1;
  if (a.major > b.major) return 1;
  if (a.minor < b.minor) return -1;
  if (a.minor > b.minor) return 1;
  if (a.patch < b.patch) return -1;
  if (a.patch > b.patch) return 1;
  return comparePrerelease(a.prerelease, b.prerelease);
}

const valid: ParsedVersion[] = [];
let invalidCount = 0;

for (const line of lines) {
  const parsed = parseVersion(line);
  if (parsed === null) {
    invalidCount++;
  } else {
    valid.push(parsed);
  }
}

// Stable sort: JS Array.prototype.sort is stable in modern engines (spec-required since ES2019).
valid.sort(compareVersions);

const outParts: string[] = [];
for (const v of valid) {
  outParts.push(v.original);
}
outParts.push(`invalid ${invalidCount}`);

const encoder = new TextEncoder();
await Deno.stdout.write(encoder.encode(outParts.join("\n") + "\n"));
