type Version = {
  raw: string;
  major: bigint;
  minor: bigint;
  patch: bigint;
  prerelease: string[] | null;
  index: number;
};

function isNumericId(s: string): boolean {
  return /^[0-9]+$/.test(s);
}

function isValidNumericCore(s: string): boolean {
  if (!/^[0-9]+$/.test(s)) return false;
  if (s.length > 1 && s[0] === "0") return false;
  if (s.length > 30) return false;
  return true;
}

function isValidPrereleaseId(s: string): boolean {
  if (s.length === 0) return false;
  if (!/^[0-9A-Za-z-]+$/.test(s)) return false;
  if (isNumericId(s)) {
    if (s.length > 1 && s[0] === "0") return false;
  }
  return true;
}

function isValidBuildId(s: string): boolean {
  if (s.length === 0) return false;
  return /^[0-9A-Za-z-]+$/.test(s);
}

function parseVersion(line: string, index: number): Version | null {
  // MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
  // Split off build first
  let rest = line;
  let buildPart: string | null = null;
  const plusIdx = rest.indexOf("+");
  if (plusIdx !== -1) {
    buildPart = rest.slice(plusIdx + 1);
    rest = rest.slice(0, plusIdx);
    // build must be non-empty and valid identifiers
    if (buildPart.length === 0) return null;
    const ids = buildPart.split(".");
    for (const id of ids) {
      if (!isValidBuildId(id)) return null;
    }
  }

  let prereleasePart: string | null = null;
  const dashIdx = rest.indexOf("-");
  if (dashIdx !== -1) {
    prereleasePart = rest.slice(dashIdx + 1);
    rest = rest.slice(0, dashIdx);
    if (prereleasePart.length === 0) return null;
    const ids = prereleasePart.split(".");
    for (const id of ids) {
      if (!isValidPrereleaseId(id)) return null;
    }
  }

  const coreParts = rest.split(".");
  if (coreParts.length !== 3) return null;
  const [maj, min, pat] = coreParts;
  if (!isValidNumericCore(maj) || !isValidNumericCore(min) || !isValidNumericCore(pat)) {
    return null;
  }

  return {
    raw: line,
    major: BigInt(maj),
    minor: BigInt(min),
    patch: BigInt(pat),
    prerelease: prereleasePart === null ? null : prereleasePart.split("."),
    index,
  };
}

function comparePrerelease(a: string[] | null, b: string[] | null): number {
  if (a === null && b === null) return 0;
  if (a === null) return 1; // no prerelease is higher
  if (b === null) return -1;
  const len = Math.min(a.length, b.length);
  for (let i = 0; i < len; i++) {
    const x = a[i];
    const y = b[i];
    const xn = isNumericId(x);
    const yn = isNumericId(y);
    if (xn && yn) {
      const xb = BigInt(x);
      const yb = BigInt(y);
      if (xb < yb) return -1;
      if (xb > yb) return 1;
    } else if (xn && !yn) {
      return -1;
    } else if (!xn && yn) {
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
  if (a.major !== b.major) return a.major < b.major ? -1 : 1;
  if (a.minor !== b.minor) return a.minor < b.minor ? -1 : 1;
  if (a.patch !== b.patch) return a.patch < b.patch ? -1 : 1;
  return comparePrerelease(a.prerelease, b.prerelease);
}

async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(1 << 16);
  let input = "";
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    input += decoder.decode(buf.subarray(0, n), { stream: true });
  }
  input += decoder.decode();

  const lines = input.split("\n");
  const versions: Version[] = [];
  let invalid = 0;
  let idx = 0;
  for (const rawLine of lines) {
    const line = rawLine.endsWith("\r") ? rawLine.slice(0, -1) : rawLine;
    if (line === "") continue;
    const v = parseVersion(line, idx++);
    if (v === null) {
      invalid++;
    } else {
      versions.push(v);
    }
  }

  versions.sort((a, b) => {
    const c = compareVersions(a, b);
    if (c !== 0) return c;
    return a.index - b.index;
  });

  const outParts: string[] = [];
  for (const v of versions) {
    outParts.push(v.raw);
  }
  outParts.push(`invalid ${invalid}`);
  const out = outParts.join("\n") + "\n";
  await Deno.stdout.write(new TextEncoder().encode(out));
}

if (import.meta.main) {
  await main();
}
