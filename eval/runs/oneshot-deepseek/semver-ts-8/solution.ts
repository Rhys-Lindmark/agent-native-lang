type Parsed = {
  major: string;
  minor: string;
  patch: string;
  prerelease: string[] | null;
  build: string[] | null;
  raw: string;
  index: number;
};

const isDigits = (s: string): boolean => /^[0-9]+$/.test(s);
const isIdent = (s: string): boolean => /^[0-9A-Za-z-]+$/.test(s);

function parseVersion(line: string, index: number): Parsed | null {
  // MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
  // Split off build first
  let rest = line;
  let build: string[] | null = null;
  const plusIdx = rest.indexOf("+");
  if (plusIdx !== -1) {
    const buildPart = rest.slice(plusIdx + 1);
    rest = rest.slice(0, plusIdx);
    if (buildPart.length === 0) return null;
    const parts = buildPart.split(".");
    for (const p of parts) {
      if (p.length === 0) return null;
      if (!isIdent(p)) return null;
    }
    build = parts;
  }

  let prerelease: string[] | null = null;
  const dashIdx = rest.indexOf("-");
  if (dashIdx !== -1) {
    const prePart = rest.slice(dashIdx + 1);
    rest = rest.slice(0, dashIdx);
    if (prePart.length === 0) return null;
    const parts = prePart.split(".");
    for (const p of parts) {
      if (p.length === 0) return null;
      if (!isIdent(p)) return null;
      if (isDigits(p)) {
        if (p.length > 1 && p[0] === "0") return null;
      }
    }
    prerelease = parts;
  }

  const coreParts = rest.split(".");
  if (coreParts.length !== 3) return null;
  for (const p of coreParts) {
    if (p.length === 0) return null;
    if (!isDigits(p)) return null;
    if (p.length > 30) return null;
    if (p.length > 1 && p[0] === "0") return null;
  }

  return {
    major: coreParts[0],
    minor: coreParts[1],
    patch: coreParts[2],
    prerelease,
    build,
    raw: line,
    index,
  };
}

function cmpNumericStrings(a: string, b: string): number {
  // Both are digit strings without leading zeros (except "0")
  if (a.length !== b.length) return a.length < b.length ? -1 : 1;
  if (a === b) return 0;
  return a < b ? -1 : 1;
}

function cmpPrerelease(a: string[] | null, b: string[] | null): number {
  if (a === null && b === null) return 0;
  if (a === null) return 1; // no prerelease > prerelease
  if (b === null) return -1;
  const len = Math.min(a.length, b.length);
  for (let i = 0; i < len; i++) {
    const x = a[i]!;
    const y = b[i]!;
    const xNum = isDigits(x);
    const yNum = isDigits(y);
    if (xNum && yNum) {
      const c = cmpNumericStrings(x, y);
      if (c !== 0) return c;
    } else if (xNum && !yNum) {
      return -1;
    } else if (!xNum && yNum) {
      return 1;
    } else {
      if (x < y) return -1;
      if (x > y) return 1;
    }
  }
  if (a.length !== b.length) return a.length < b.length ? -1 : 1;
  return 0;
}

function cmp(a: Parsed, b: Parsed): number {
  const c1 = cmpNumericStrings(a.major, b.major);
  if (c1 !== 0) return c1;
  const c2 = cmpNumericStrings(a.minor, b.minor);
  if (c2 !== 0) return c2;
  const c3 = cmpNumericStrings(a.patch, b.patch);
  if (c3 !== 0) return c3;
  return cmpPrerelease(a.prerelease, b.prerelease);
}

function main(): void {
  const decoder = new TextDecoder();
  const encoder = new TextEncoder();
  const buf = new Uint8Array(1 << 20);
  let input = "";
  while (true) {
    const n = Deno.stdin.readSync(buf);
    if (n === null) break;
    input += decoder.decode(buf.subarray(0, n), { stream: true });
  }
  input += decoder.decode();

  const lines = input.split("\n");
  if (lines.length > 0 && lines[lines.length - 1] === "") {
    lines.pop();
  }

  const valid: Parsed[] = [];
  let invalidCount = 0;
  let idx = 0;
  for (const line of lines) {
    if (line === "") continue;
    const parsed = parseVersion(line, idx++);
    if (parsed === null) {
      invalidCount++;
    } else {
      valid.push(parsed);
    }
  }

  valid.sort((a, b) => {
    const c = cmp(a, b);
    if (c !== 0) return c;
    return a.index - b.index;
  });

  const out: string[] = [];
  for (const v of valid) out.push(v.raw);
  out.push(`invalid ${invalidCount}`);
  Deno.stdout.writeSync(encoder.encode(out.join("\n") + "\n"));
}

main();
