type Parsed = {
  raw: string;
  major: bigint;
  minor: bigint;
  patch: bigint;
  pre: string[] | null;
};

const isDigits = (s: string): boolean => /^[0-9]+$/.test(s);

const validNumericCore = (s: string): boolean => {
  if (!isDigits(s)) return false;
  if (s.length > 1 && s[0] === "0") return false;
  return true;
};

const validPreId = (s: string): boolean => {
  if (!/^[0-9A-Za-z-]+$/.test(s)) return false;
  if (isDigits(s) && s.length > 1 && s[0] === "0") return false;
  return true;
};

const validBuildId = (s: string): boolean => /^[0-9A-Za-z-]+$/.test(s);

function parseVersion(line: string): Parsed | null {
  // MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
  const m = /^([0-9]+)\.([0-9]+)\.([0-9]+)(?:-([0-9A-Za-z.-]+))?(?:\+([0-9A-Za-z.-]+))?$/.exec(line);
  if (!m) return null;
  const [, majS, minS, patS, preS, buildS] = m;
  if (!validNumericCore(majS) || !validNumericCore(minS) || !validNumericCore(patS)) return null;
  if (majS.length > 30 || minS.length > 30 || patS.length > 30) return null;

  let pre: string[] | null = null;
  if (preS !== undefined) {
    const ids = preS.split(".");
    for (const id of ids) {
      if (!validPreId(id)) return null;
    }
    pre = ids;
  }
  if (buildS !== undefined) {
    const ids = buildS.split(".");
    for (const id of ids) {
      if (!validBuildId(id)) return null;
    }
  }

  return {
    raw: line,
    major: BigInt(majS),
    minor: BigInt(minS),
    patch: BigInt(patS),
    pre,
  };
}

function comparePreId(a: string, b: string): number {
  const an = isDigits(a);
  const bn = isDigits(b);
  if (an && bn) {
    const av = BigInt(a);
    const bv = BigInt(b);
    if (av < bv) return -1;
    if (av > bv) return 1;
    return 0;
  }
  if (an && !bn) return -1;
  if (!an && bn) return 1;
  // both non-numeric: ASCII order
  if (a < b) return -1;
  if (a > b) return 1;
  return 0;
}

function compareParsed(a: Parsed, b: Parsed): number {
  if (a.major !== b.major) return a.major < b.major ? -1 : 1;
  if (a.minor !== b.minor) return a.minor < b.minor ? -1 : 1;
  if (a.patch !== b.patch) return a.patch < b.patch ? -1 : 1;

  if (a.pre === null && b.pre === null) return 0;
  if (a.pre === null) return 1;
  if (b.pre === null) return -1;

  const len = Math.min(a.pre.length, b.pre.length);
  for (let i = 0; i < len; i++) {
    const c = comparePreId(a.pre[i], b.pre[i]);
    if (c !== 0) return c;
  }
  if (a.pre.length < b.pre.length) return -1;
  if (a.pre.length > b.pre.length) return 1;
  return 0;
}

async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(65536);
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    chunks.push(buf.slice(0, n));
  }
  let text = "";
  for (const c of chunks) text += decoder.decode(c, { stream: true });
  text += decoder.decode();

  const lines = text.split(/\r?\n/);
  // If input ends with newline, last element is "" -> skipped as empty anyway.

  const valid: Parsed[] = [];
  let invalid = 0;

  for (const line of lines) {
    if (line === "") continue;
    const p = parseVersion(line);
    if (p === null) {
      invalid++;
    } else {
      valid.push(p);
    }
  }

  // stable sort: Array.prototype.sort is stable in modern JS/Deno
  valid.sort(compareParsed);

  const outParts: string[] = [];
  for (const v of valid) outParts.push(v.raw);
  outParts.push(`invalid ${invalid}`);
  const out = outParts.join("\n") + "\n";
  await Deno.stdout.write(new TextEncoder().encode(out));
}

if (import.meta.main) {
  await main();
}
