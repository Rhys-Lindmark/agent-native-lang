type Version = {
  major: string;
  minor: string;
  patch: string;
  prerelease: string[] | null;
  build: string[] | null;
  raw: string;
  index: number;
};

const NUM_RE = /^(0|[1-9][0-9]*)$/;
const IDENT_RE = /^[0-9A-Za-z-]+$/;

function parseVersion(line: string, index: number): Version | null {
  // MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
  let rest = line;
  let build: string[] | null = null;
  const plusIdx = rest.indexOf("+");
  if (plusIdx !== -1) {
    const buildStr = rest.slice(plusIdx + 1);
    rest = rest.slice(0, plusIdx);
    if (buildStr.length === 0) return null;
    build = buildStr.split(".");
    for (const id of build) {
      if (id.length === 0 || !IDENT_RE.test(id)) return null;
    }
  }

  let prerelease: string[] | null = null;
  const dashIdx = rest.indexOf("-");
  if (dashIdx !== -1) {
    const preStr = rest.slice(dashIdx + 1);
    rest = rest.slice(0, dashIdx);
    if (preStr.length === 0) return null;
    prerelease = preStr.split(".");
    for (const id of prerelease) {
      if (id.length === 0 || !IDENT_RE.test(id)) return null;
      if (/^[0-9]+$/.test(id) && id.length > 1 && id[0] === "0") return null;
    }
  }

  const parts = rest.split(".");
  if (parts.length !== 3) return null;
  const [major, minor, patch] = parts;
  for (const p of parts) {
    if (!NUM_RE.test(p)) return null;
    if (p.length > 30) return null;
  }

  return { major, minor, patch, prerelease, build, raw: line, index };
}

function cmpNumericStrings(a: string, b: string): number {
  if (a.length !== b.length) return a.length < b.length ? -1 : 1;
  if (a === b) return 0;
  return a < b ? -1 : 1;
}

function cmpPrerelease(a: string[] | null, b: string[] | null): number {
  if (a === null && b === null) return 0;
  if (a === null) return 1;
  if (b === null) return -1;
  const len = Math.min(a.length, b.length);
  for (let i = 0; i < len; i++) {
    const x = a[i];
    const y = b[i];
    const xNum = /^[0-9]+$/.test(x);
    const yNum = /^[0-9]+$/.test(y);
    if (xNum && yNum) {
      const c = cmpNumericStrings(x, y);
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

function cmpVersion(a: Version, b: Version): number {
  let c = cmpNumericStrings(a.major, b.major);
  if (c !== 0) return c;
  c = cmpNumericStrings(a.minor, b.minor);
  if (c !== 0) return c;
  c = cmpNumericStrings(a.patch, b.patch);
  if (c !== 0) return c;
  return cmpPrerelease(a.prerelease, b.prerelease);
}

async function main() {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(65536);
  let input = "";
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    input += decoder.decode(buf.subarray(0, n), { stream: true });
  }
  input += decoder.decode();

  const lines = input.split("\n");
  // Handle possible trailing \r
  const versions: Version[] = [];
  let invalid = 0;
  let idx = 0;
  for (let i = 0; i < lines.length; i++) {
    let line = lines[i];
    if (line.endsWith("\r")) line = line.slice(0, -1);
    if (line.length === 0) continue;
    const v = parseVersion(line, idx);
    if (v === null) {
      invalid++;
    } else {
      versions.push(v);
    }
    idx++;
  }

  versions.sort((a, b) => {
    const c = cmpVersion(a, b);
    if (c !== 0) return c;
    return a.index - b.index;
  });

  const out: string[] = [];
  for (const v of versions) out.push(v.raw);
  out.push(`invalid ${invalid}`);
  const encoder = new TextEncoder();
  await Deno.stdout.write(encoder.encode(out.join("\n") + "\n"));
}

await main();
