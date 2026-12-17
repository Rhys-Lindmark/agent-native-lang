type Parsed = {
  original: string;
  major: string;
  minor: string;
  patch: string;
  prerelease: string[] | null;
};

const isDigits = (s: string): boolean => s.length > 0 && /^[0-9]+$/.test(s);

const validNumericPart = (s: string): boolean =>
  isDigits(s) && (s === "0" || s[0] !== "0");

const validIdentifier = (s: string): boolean => {
  if (s.length === 0) return false;
  if (!/^[0-9A-Za-z-]+$/.test(s)) return false;
  if (isDigits(s)) {
    return s === "0" || s[0] !== "0";
  }
  return true;
};

const validBuildIdentifier = (s: string): boolean =>
  s.length > 0 && /^[0-9A-Za-z-]+$/.test(s);

const parseVersion = (line: string): Parsed | null => {
  // MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
  let rest = line;
  let build: string | undefined;
  const plusIdx = rest.indexOf("+");
  if (plusIdx !== -1) {
    build = rest.slice(plusIdx + 1);
    rest = rest.slice(0, plusIdx);
    const parts = build.split(".");
    if (parts.length === 0) return null;
    for (const p of parts) {
      if (!validBuildIdentifier(p)) return null;
    }
  }

  let prerelease: string | undefined;
  const dashIdx = rest.indexOf("-");
  if (dashIdx !== -1) {
    prerelease = rest.slice(dashIdx + 1);
    rest = rest.slice(0, dashIdx);
    const parts = prerelease.split(".");
    if (parts.length === 0) return null;
    for (const p of parts) {
      if (!validIdentifier(p)) return null;
    }
  }

  const nums = rest.split(".");
  if (nums.length !== 3) return null;
  for (const n of nums) {
    if (!validNumericPart(n)) return null;
  }

  return {
    original: line,
    major: nums[0]!,
    minor: nums[1]!,
    patch: nums[2]!,
    prerelease: prerelease === undefined ? null : prerelease.split("."),
  };
};

const cmpNumericString = (a: string, b: string): number => {
  // Compare decimal strings without leading zeros (except "0").
  if (a.length !== b.length) return a.length < b.length ? -1 : 1;
  if (a === b) return 0;
  return a < b ? -1 : 1;
};

const cmpPrerelease = (a: string[] | null, b: string[] | null): number => {
  if (a === null && b === null) return 0;
  if (a === null) return 1; // no prerelease is higher
  if (b === null) return -1;

  const len = Math.min(a.length, b.length);
  for (let i = 0; i < len; i++) {
    const x = a[i]!;
    const y = b[i]!;
    const xNum = isDigits(x);
    const yNum = isDigits(y);
    if (xNum && yNum) {
      const c = cmpNumericString(x, y);
      if (c !== 0) return c;
    } else if (xNum && !yNum) {
      return -1;
    } else if (!xNum && yNum) {
      return 1;
    } else {
      if (x !== y) return x < y ? -1 : 1;
    }
  }
  if (a.length !== b.length) return a.length < b.length ? -1 : 1;
  return 0;
};

const cmpVersion = (a: Parsed, b: Parsed): number => {
  let c = cmpNumericString(a.major, b.major);
  if (c !== 0) return c;
  c = cmpNumericString(a.minor, b.minor);
  if (c !== 0) return c;
  c = cmpNumericString(a.patch, b.patch);
  if (c !== 0) return c;
  return cmpPrerelease(a.prerelease, b.prerelease);
};

const main = async (): Promise<void> => {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(1 << 16);
  let text = "";
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    text += decoder.decode(buf.subarray(0, n), { stream: true });
  }
  text += decoder.decode();

  const lines = text.split("\n");
  // Handle possible trailing \r from CRLF
  const cleaned = lines.map((l) => (l.endsWith("\r") ? l.slice(0, -1) : l));

  const valid: Parsed[] = [];
  let invalidCount = 0;

  for (const line of cleaned) {
    if (line === "") continue;
    const parsed = parseVersion(line);
    if (parsed === null) {
      invalidCount++;
    } else {
      valid.push(parsed);
    }
  }

  // Stable sort: JS sort is stable in modern engines, but add index tiebreak for safety.
  const indexed = valid.map((v, i) => ({ v, i }));
  indexed.sort((x, y) => {
    const c = cmpVersion(x.v, y.v);
    if (c !== 0) return c;
    return x.i - y.i;
  });

  const outParts: string[] = [];
  for (const { v } of indexed) outParts.push(v.original);
  outParts.push(`invalid ${invalidCount}`);

  const encoder = new TextEncoder();
  await Deno.stdout.write(encoder.encode(outParts.join("\n") + "\n"));
};

if (import.meta.main) {
  await main();
}
