import * as fs from "fs";

type Identifier = { num: bigint | null; str: string };

interface ParsedVersion {
  line: string;
  major: bigint;
  minor: bigint;
  patch: bigint;
  prerelease: Identifier[] | null;
  index: number;
}

const NUMERIC_ID = /^[0-9A-Za-z-]+$/;
const NUMERIC_ONLY = /^[0-9]+$/;

function parseNumeric(s: string): bigint | null {
  if (s.length === 0) return null;
  if (s.length > 1 && s[0] === "0") return null;
  for (let i = 0; i < s.length; i++) {
    const c = s.charCodeAt(i);
    if (c < 48 || c > 57) return null;
  }
  return BigInt(s);
}

function parseIdentifiers(s: string, isPrerelease: boolean): Identifier[] | null {
  if (s.length === 0) return null;
  const parts = s.split(".");
  const result: Identifier[] = [];
  for (const p of parts) {
    if (p.length === 0) return null;
    if (!NUMERIC_ID.test(p)) return null;
    if (isPrerelease && NUMERIC_ONLY.test(p)) {
      const n = parseNumeric(p);
      if (n === null) return null;
      result.push({ num: n, str: p });
    } else {
      result.push({ num: null, str: p });
    }
  }
  return result;
}

function parseLine(line: string): ParsedVersion | null {
  // Find build separator '+'
  let buildIdx = line.indexOf("+");
  let core: string;
  if (buildIdx !== -1) {
    core = line.substring(0, buildIdx);
    const buildPart = line.substring(buildIdx + 1);
    if (parseIdentifiers(buildPart, false) === null) return null;
    // Ensure no more '+' in buildPart
    if (buildPart.indexOf("+") !== -1) return null;
  } else {
    core = line;
  }

  // Find prerelease separator '-'
  // The first '-' after the core version prefix. Core is MAJOR.MINOR.PATCH
  // We need to find the first '-' that comes after the patch digits.
  // Actually prerelease starts at the first '-' in core (since MAJOR.MINOR.PATCH are digits only).
  let preIdx = core.indexOf("-");
  let versionPart: string;
  let prerelease: Identifier[] | null = null;
  if (preIdx !== -1) {
    versionPart = core.substring(0, preIdx);
    const prePart = core.substring(preIdx + 1);
    prerelease = parseIdentifiers(prePart, true);
    if (prerelease === null) return null;
  } else {
    versionPart = core;
  }

  const nums = versionPart.split(".");
  if (nums.length !== 3) return null;
  const major = parseNumeric(nums[0]);
  const minor = parseNumeric(nums[1]);
  const patch = parseNumeric(nums[2]);
  if (major === null || minor === null || patch === null) return null;

  return {
    line,
    major,
    minor,
    patch,
    prerelease,
    index: 0,
  };
}

function compareIdentifiers(a: Identifier[], b: Identifier[]): number {
  const len = Math.min(a.length, b.length);
  for (let i = 0; i < len; i++) {
    const x = a[i];
    const y = b[i];
    if (x.num !== null && y.num !== null) {
      if (x.num < y.num) return -1;
      if (x.num > y.num) return 1;
    } else if (x.num !== null && y.num === null) {
      return -1;
    } else if (x.num === null && y.num !== null) {
      return 1;
    } else {
      // both non-numeric, ASCII order
      if (x.str < y.str) return -1;
      if (x.str > y.str) return 1;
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
  // Prerelease
  if (a.prerelease === null && b.prerelease === null) return 0;
  if (a.prerelease === null) return 1; // no prerelease > prerelease
  if (b.prerelease === null) return -1;
  return compareIdentifiers(a.prerelease, b.prerelease);
}

function main(): void {
  let input: string;
  try {
    input = fs.readFileSync(0, "utf8");
  } catch (e) {
    process.stdout.write("ERR\n");
    process.exit(0);
    return;
  }

  const lines = input.split("\n");
  const valid: ParsedVersion[] = [];
  let invalidCount = 0;
  let idx = 0;

  for (const rawLine of lines) {
    // Strip trailing \r if present
    let line = rawLine;
    if (line.endsWith("\r")) line = line.substring(0, line.length - 1);
    if (line.length === 0) continue;
    const parsed = parseLine(line);
    if (parsed === null) {
      invalidCount++;
    } else {
      parsed.index = idx++;
      valid.push(parsed);
    }
  }

  valid.sort((a, b) => {
    const c = compareVersions(a, b);
    if (c !== 0) return c;
    return a.index - b.index;
  });

  const outParts: string[] = [];
  for (const v of valid) outParts.push(v.line);
  outParts.push(`invalid ${invalidCount}`);
  process.stdout.write(outParts.join("\n") + "\n");
}

main();
