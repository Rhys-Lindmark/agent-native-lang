import * as fs from "fs";

type Version = {
  line: string;
  major: string;
  minor: string;
  patch: string;
  prerelease: string[] | null;
  build: string[] | null;
  index: number;
};

const MAX_DIGITS = 30;

function isDigits(s: string): boolean {
  if (s.length === 0) return false;
  for (let i = 0; i < s.length; i++) {
    const c = s.charCodeAt(i);
    if (c < 48 || c > 57) return false;
  }
  return true;
}

function isIdentifierChar(c: number): boolean {
  return (
    (c >= 48 && c <= 57) || // 0-9
    (c >= 65 && c <= 90) || // A-Z
    (c >= 97 && c <= 122) || // a-z
    c === 45 // -
  );
}

function validNumericPart(s: string): boolean {
  if (!isDigits(s)) return false;
  if (s.length > MAX_DIGITS) return false;
  if (s.length > 1 && s.charCodeAt(0) === 48) return false;
  return true;
}

function validIdentifier(s: string, isPrerelease: boolean): boolean {
  if (s.length === 0) return false;
  for (let i = 0; i < s.length; i++) {
    if (!isIdentifierChar(s.charCodeAt(i))) return false;
  }
  if (isPrerelease && isDigits(s)) {
    if (s.length > 1 && s.charCodeAt(0) === 48) return false;
  }
  return true;
}

function parseVersion(line: string, index: number): Version | null {
  if (line.length === 0) return null;

  // Find build separator '+' (must be at most one, and only after prerelease part)
  let plusIdx = -1;
  for (let i = 0; i < line.length; i++) {
    const c = line.charCodeAt(i);
    if (c === 43) {
      if (plusIdx !== -1) return null;
      plusIdx = i;
    }
  }

  let coreAndPre: string;
  let build: string[] | null = null;
  if (plusIdx !== -1) {
    coreAndPre = line.slice(0, plusIdx);
    const buildStr = line.slice(plusIdx + 1);
    if (buildStr.length === 0) return null;
    build = buildStr.split(".");
    for (const id of build) {
      if (!validIdentifier(id, false)) return null;
    }
  } else {
    coreAndPre = line;
  }

  // Find prerelease separator '-'
  let dashIdx = -1;
  for (let i = 0; i < coreAndPre.length; i++) {
    if (coreAndPre.charCodeAt(i) === 45) {
      dashIdx = i;
      break;
    }
  }

  let core: string;
  let prerelease: string[] | null = null;
  if (dashIdx !== -1) {
    core = coreAndPre.slice(0, dashIdx);
    const preStr = coreAndPre.slice(dashIdx + 1);
    if (preStr.length === 0) return null;
    prerelease = preStr.split(".");
    for (const id of prerelease) {
      if (!validIdentifier(id, true)) return null;
    }
  } else {
    core = coreAndPre;
  }

  const parts = core.split(".");
  if (parts.length !== 3) return null;
  const [major, minor, patch] = parts;
  if (!validNumericPart(major)) return null;
  if (!validNumericPart(minor)) return null;
  if (!validNumericPart(patch)) return null;

  return { line, major, minor, patch, prerelease, build, index };
}

function compareNumericStrings(a: string, b: string): number {
  if (a.length !== b.length) return a.length < b.length ? -1 : 1;
  if (a === b) return 0;
  return a < b ? -1 : 1;
}

function comparePrerelease(a: string[] | null, b: string[] | null): number {
  if (a === null && b === null) return 0;
  if (a === null) return 1; // no prerelease > prerelease
  if (b === null) return -1;
  const len = Math.min(a.length, b.length);
  for (let i = 0; i < len; i++) {
    const x = a[i];
    const y = b[i];
    const xNum = isDigits(x);
    const yNum = isDigits(y);
    if (xNum && yNum) {
      const c = compareNumericStrings(x, y);
      if (c !== 0) return c;
    } else if (xNum) {
      return -1;
    } else if (yNum) {
      return 1;
    } else {
      if (x !== y) return x < y ? -1 : 1;
    }
  }
  if (a.length !== b.length) return a.length < b.length ? -1 : 1;
  return 0;
}

function compareVersions(a: Version, b: Version): number {
  let c = compareNumericStrings(a.major, b.major);
  if (c !== 0) return c;
  c = compareNumericStrings(a.minor, b.minor);
  if (c !== 0) return c;
  c = compareNumericStrings(a.patch, b.patch);
  if (c !== 0) return c;
  return comparePrerelease(a.prerelease, b.prerelease);
}

function main(): void {
  const input = fs.readFileSync(0, "utf8");
  const lines = input.split("\n");
  const valid: Version[] = [];
  let invalid = 0;
  let idx = 0;
  for (const rawLine of lines) {
    // Remove trailing \r if present
    const line = rawLine.endsWith("\r") ? rawLine.slice(0, -1) : rawLine;
    if (line.length === 0) continue;
    const v = parseVersion(line, idx);
    if (v === null) {
      invalid++;
    } else {
      valid.push(v);
    }
    idx++;
  }

  valid.sort((a, b) => {
    const c = compareVersions(a, b);
    if (c !== 0) return c;
    return a.index - b.index;
  });

  const out: string[] = [];
  for (const v of valid) out.push(v.line);
  out.push(`invalid ${invalid}`);
  fs.writeFileSync(1, out.join("\n") + "\n");
}

try {
  main();
} catch (e) {
  try {
    fs.writeFileSync(1, "ERR\n");
  } catch {
    // ignore
  }
}
process.exit(0);
