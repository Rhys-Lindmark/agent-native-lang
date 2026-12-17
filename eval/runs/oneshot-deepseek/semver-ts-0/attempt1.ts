type PrereleaseId = { numeric: true; value: bigint } | { numeric: false; value: string };

type ParsedVersion = {
  major: bigint;
  minor: bigint;
  patch: bigint;
  prerelease: PrereleaseId[] | null;
};

function isDigit(c: string): boolean {
  return c >= "0" && c <= "9";
}

function isAlnumDash(c: string): boolean {
  return (
    (c >= "0" && c <= "9") ||
    (c >= "A" && c <= "Z") ||
    (c >= "a" && c <= "z") ||
    c === "-"
  );
}

function parseNumericPart(s: string): bigint | null {
  if (s.length === 0) return null;
  if (s.length > 1 && s[0] === "0") return null;
  for (let i = 0; i < s.length; i++) {
    if (!isDigit(s[i])) return null;
  }
  if (s.length > 30) return null;
  return BigInt(s);
}

function parseIdentifiers(s: string, isPrerelease: boolean): string[] | null {
  if (s.length === 0) return null;
  const parts = s.split(".");
  for (const part of parts) {
    if (part.length === 0) return null;
    for (let i = 0; i < part.length; i++) {
      if (!isAlnumDash(part[i])) return null;
    }
    if (isPrerelease) {
      let allDigits = true;
      for (let i = 0; i < part.length; i++) {
        if (!isDigit(part[i])) {
          allDigits = false;
          break;
        }
      }
      if (allDigits && part.length > 1 && part[0] === "0") return null;
    }
  }
  return parts;
}

function parseVersion(line: string): ParsedVersion | null {
  let buildIdx = -1;
  for (let i = 0; i < line.length; i++) {
    if (line[i] === "+") {
      if (buildIdx !== -1) return null;
      buildIdx = i;
    }
  }

  let core = line;
  if (buildIdx !== -1) {
    const buildPart = line.slice(buildIdx + 1);
    if (parseIdentifiers(buildPart, false) === null) return null;
    core = line.slice(0, buildIdx);
  }

  let preIdx = -1;
  for (let i = 0; i < core.length; i++) {
    if (core[i] === "-") {
      if (preIdx !== -1) return null;
      preIdx = i;
    }
  }

  let versionCore = core;
  let prerelease: PrereleaseId[] | null = null;

  if (preIdx !== -1) {
    const prePart = core.slice(preIdx + 1);
    const ids = parseIdentifiers(prePart, true);
    if (ids === null) return null;
    prerelease = ids.map((id) => {
      let allDigits = true;
      for (let i = 0; i < id.length; i++) {
        if (!isDigit(id[i])) {
          allDigits = false;
          break;
        }
      }
      if (allDigits) {
        return { numeric: true, value: BigInt(id) } as PrereleaseId;
      }
      return { numeric: false, value: id } as PrereleaseId;
    });
    versionCore = core.slice(0, preIdx);
  }

  const nums = versionCore.split(".");
  if (nums.length !== 3) return null;
  const major = parseNumericPart(nums[0]);
  const minor = parseNumericPart(nums[1]);
  const patch = parseNumericPart(nums[2]);
  if (major === null || minor === null || patch === null) return null;

  return { major, minor, patch, prerelease };
}

function cmpBigInt(a: bigint, b: bigint): number {
  return a < b ? -1 : a > b ? 1 : 0;
}

function cmpPrerelease(a: PrereleaseId[] | null, b: PrereleaseId[] | null): number {
  if (a === null && b === null) return 0;
  if (a === null) return 1;
  if (b === null) return -1;
  const len = Math.min(a.length, b.length);
  for (let i = 0; i < len; i++) {
    const x = a[i];
    const y = b[i];
    if (x.numeric && y.numeric) {
      const c = cmpBigInt(x.value, y.value);
      if (c !== 0) return c;
    } else if (x.numeric && !y.numeric) {
      return -1;
    } else if (!x.numeric && y.numeric) {
      return 1;
    } else if (!x.numeric && !y.numeric) {
      if (x.value < y.value) return -1;
      if (x.value > y.value) return 1;
    }
  }
  return a.length - b.length;
}

function cmpVersion(a: ParsedVersion, b: ParsedVersion): number {
  let c = cmpBigInt(a.major, b.major);
  if (c !== 0) return c;
  c = cmpBigInt(a.minor, b.minor);
  if (c !== 0) return c;
  c = cmpBigInt(a.patch, b.patch);
  if (c !== 0) return c;
  return cmpPrerelease(a.prerelease, b.prerelease);
}

const decoder = new TextDecoder();
const chunks: Uint8Array[] = [];
const buf = new Uint8Array(65536);
while (true) {
  const n = await Deno.stdin.read(buf);
  if (n === null) break;
  chunks.push(buf.slice(0, n));
}
let total = 0;
for (const c of chunks) total += c.length;
const all = new Uint8Array(total);
let off = 0;
for (const c of chunks) {
  all.set(c, off);
  off += c.length;
}
const text = decoder.decode(all);

const lines = text.split("\n");

type Entry = {
  line: string;
  parsed: ParsedVersion;
  index: number;
};

const valid: Entry[] = [];
let invalidCount = 0;
let idx = 0;

for (const rawLine of lines) {
  let line = rawLine;
  if (line.endsWith("\r")) line = line.slice(0, -1);
  if (line.length === 0) continue;
  const parsed = parseVersion(line);
  if (parsed === null) {
    invalidCount++;
  } else {
    valid.push({ line, parsed, index: idx });
  }
  idx++;
}

valid.sort((a, b) => {
  const c = cmpVersion(a.parsed, b.parsed);
  if (c !== 0) return c;
  return a.index - b.index;
});

const outParts: string[] = [];
for (const e of valid) outParts.push(e.line);
outParts.push(`invalid ${invalidCount}`);

const encoder = new TextEncoder();
const result = outParts.join("\n") + "\n";
await Deno.stdout.write(encoder.encode(result));
