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
  let out = "";
  for (const [v, s] of VALUES) {
    while (n >= v) {
      out += s;
      n -= v;
    }
  }
  return out;
}

function fromRoman(s: string): number | null {
  if (s.length === 0) return null;
  // Canonical check: must be uppercase A-Z roman letters only
  if (!/^[IVXLCDM]+$/.test(s)) return null;
  let i = 0;
  let total = 0;
  for (const [v, sym] of VALUES) {
    while (s.startsWith(sym, i)) {
      total += v;
      i += sym.length;
    }
  }
  if (i !== s.length) return null;
  if (total < 1 || total > 3999) return null;
  // Exact canonical form check
  if (toRoman(total) !== s) return null;
  return total;
}

function parseDecimal(s: string): number | null {
  if (!/^[1-9][0-9]*$/.test(s)) return null;
  const n = Number(s);
  if (!Number.isSafeInteger(n)) return null;
  if (n < 1 || n > 3999) return null;
  return n;
}

function processLine(line: string): string {
  const tokens = line.split(" ");
  if (tokens.length === 0 || tokens.some((t) => t === "")) return "ERR";

  if (tokens[0] === "toroman") {
    if (tokens.length !== 2) return "ERR";
    const n = parseDecimal(tokens[1]);
    if (n === null) return "ERR";
    return toRoman(n);
  }

  if (tokens[0] === "fromroman") {
    if (tokens.length !== 2) return "ERR";
    const v = fromRoman(tokens[1]);
    if (v === null) return "ERR";
    return String(v);
  }

  if (tokens[0] === "add") {
    if (tokens.length !== 3) return "ERR";
    const a = fromRoman(tokens[1]);
    const b = fromRoman(tokens[2]);
    if (a === null || b === null) return "ERR";
    const sum = a + b;
    if (sum < 1 || sum > 3999) return "ERR";
    return toRoman(sum);
  }

  return "ERR";
}

const decoder = new TextDecoder();
const encoder = new TextEncoder();
const buf = new Uint8Array(65536);
let pending = "";
const out: string[] = [];

while (true) {
  const n = await Deno.stdin.read(buf);
  if (n === null) break;
  pending += decoder.decode(buf.subarray(0, n), { stream: true });
  let idx: number;
  while ((idx = pending.indexOf("\n")) !== -1) {
    let line = pending.slice(0, idx);
    pending = pending.slice(idx + 1);
    if (line.endsWith("\r")) line = line.slice(0, -1);
    if (line.trim() === "") continue;
    out.push(processLine(line));
  }
}

pending += decoder.decode();
if (pending.length > 0) {
  let line = pending;
  if (line.endsWith("\r")) line = line.slice(0, -1);
  if (line.trim() !== "") out.push(processLine(line));
}

if (out.length > 0) {
  await Deno.stdout.write(encoder.encode(out.join("\n") + "\n"));
}
