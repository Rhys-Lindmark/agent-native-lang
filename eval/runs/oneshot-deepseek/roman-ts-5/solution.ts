const VALUES: [number, string][] = [
  [1000, "M"],
  [900, "CM"],
  [500, "D"],
  [400, "CD"],
  [100, "C"],
  [90, "XC"],
  [50, "L"],
  [40, "XL"],
  [10, "X"],
  [9, "IX"],
  [5, "V"],
  [4, "IV"],
  [1, "I"],
];

function toRoman(n: number): string {
  let result = "";
  for (const [value, symbol] of VALUES) {
    while (n >= value) {
      result += symbol;
      n -= value;
    }
  }
  return result;
}

function fromRoman(s: string): number | null {
  let n = 0;
  let i = 0;
  for (const [value, symbol] of VALUES) {
    while (s.startsWith(symbol, i)) {
      n += value;
      i += symbol.length;
    }
  }
  if (i !== s.length || n < 1 || n > 3999) return null;
  if (toRoman(n) !== s) return null;
  return n;
}

function isCanonicalInteger(s: string): number | null {
  if (!/^[1-9][0-9]*$/.test(s)) return null;
  const n = Number(s);
  if (!Number.isSafeInteger(n) || n < 1 || n > 3999) return null;
  return n;
}

function isCanonicalRoman(s: string): number | null {
  if (!/^[IVXLCDM]+$/.test(s)) return null;
  return fromRoman(s);
}

const decoder = new TextDecoder();
const encoder = new TextEncoder();

let input = "";
const buf = new Uint8Array(65536);
while (true) {
  const n = Deno.stdin.readSync(buf);
  if (n === null) break;
  input += decoder.decode(buf.subarray(0, n));
}

const lines = input.split("\n");
const out: string[] = [];

for (const rawLine of lines) {
  const line = rawLine.trim();
  if (line === "") continue;
  const tokens = line.split(" ");
  if (tokens.some((t) => t === "")) {
    out.push("ERR");
    continue;
  }
  const cmd = tokens[0];
  if (cmd === "toroman") {
    if (tokens.length !== 2) {
      out.push("ERR");
      continue;
    }
    const n = isCanonicalInteger(tokens[1]);
    if (n === null) {
      out.push("ERR");
    } else {
      out.push(toRoman(n));
    }
  } else if (cmd === "fromroman") {
    if (tokens.length !== 2) {
      out.push("ERR");
      continue;
    }
    const n = isCanonicalRoman(tokens[1]);
    if (n === null) {
      out.push("ERR");
    } else {
      out.push(String(n));
    }
  } else if (cmd === "add") {
    if (tokens.length !== 3) {
      out.push("ERR");
      continue;
    }
    const a = isCanonicalRoman(tokens[1]);
    const b = isCanonicalRoman(tokens[2]);
    if (a === null || b === null) {
      out.push("ERR");
      continue;
    }
    const sum = a + b;
    if (sum < 1 || sum > 3999) {
      out.push("ERR");
    } else {
      out.push(toRoman(sum));
    }
  } else {
    out.push("ERR");
  }
}

if (out.length > 0) {
  Deno.stdout.writeSync(encoder.encode(out.join("\n") + "\n"));
}
