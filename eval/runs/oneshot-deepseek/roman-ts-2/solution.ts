const VALUES: ReadonlyArray<[number, string]> = [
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
  for (const [value, sym] of VALUES) {
    while (n >= value) {
      result += sym;
      n -= value;
    }
  }
  return result;
}

function fromRoman(s: string): number | null {
  if (s.length === 0) return null;
  let i = 0;
  let total = 0;
  for (const [value, sym] of VALUES) {
    while (s.startsWith(sym, i)) {
      total += value;
      i += sym.length;
    }
  }
  if (i !== s.length) return null;
  if (total < 1 || total > 3999) return null;
  if (toRoman(total) !== s) return null;
  return total;
}

function parsePositiveInt(s: string): number | null {
  if (!/^[1-9][0-9]*$/.test(s)) return null;
  const n = Number(s);
  if (!Number.isSafeInteger(n)) return null;
  return n;
}

function processLine(line: string): string {
  const tokens = line.split(" ");
  if (tokens.length === 0 || tokens[0] === "") return "ERR";
  const cmd = tokens[0];
  if (cmd === "toroman") {
    if (tokens.length !== 2) return "ERR";
    const n = parsePositiveInt(tokens[1]);
    if (n === null || n < 1 || n > 3999) return "ERR";
    return toRoman(n);
  } else if (cmd === "fromroman") {
    if (tokens.length !== 2) return "ERR";
    const v = fromRoman(tokens[1]);
    if (v === null) return "ERR";
    return String(v);
  } else if (cmd === "add") {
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
const chunks: Uint8Array[] = [];
const buf = new Uint8Array(65536);
while (true) {
  const n = Deno.stdin.readSync(buf);
  if (n === null) break;
  chunks.push(buf.slice(0, n));
}
let totalLen = 0;
for (const c of chunks) totalLen += c.length;
const all = new Uint8Array(totalLen);
let off = 0;
for (const c of chunks) {
  all.set(c, off);
  off += c.length;
}
const input = decoder.decode(all);
const lines = input.split("\n");
const outputLines: string[] = [];
for (const rawLine of lines) {
  const line = rawLine.replace(/\r$/, "");
  if (line.trim() === "") continue;
  outputLines.push(processLine(line));
}
const out = outputLines.join("\n") + (outputLines.length > 0 ? "\n" : "");
Deno.stdout.writeSync(new TextEncoder().encode(out));
