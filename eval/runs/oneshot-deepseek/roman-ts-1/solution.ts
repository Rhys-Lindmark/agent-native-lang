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
  if (n < 1 || n > 3999) throw new Error("out of range");
  let result = "";
  for (const [value, symbol] of VALUES) {
    while (n >= value) {
      result += symbol;
      n -= value;
    }
  }
  return result;
}

function fromRoman(s: string): number {
  if (s.length === 0) throw new Error("empty");
  let n = 0;
  let i = 0;
  for (const [value, symbol] of VALUES) {
    while (s.startsWith(symbol, i)) {
      n += value;
      i += symbol.length;
    }
  }
  if (i !== s.length) throw new Error("invalid");
  // verify canonical
  if (toRoman(n) !== s) throw new Error("non-canonical");
  return n;
}

function isValidDecimal(s: string): boolean {
  if (s.length === 0) return false;
  if (s.length > 1 && s[0] === "0") return false;
  for (const c of s) {
    if (c < "0" || c > "9") return false;
  }
  return true;
}

function processLine(line: string): string {
  const tokens = line.split(" ");
  if (tokens.length === 0) return "ERR";
  const cmd = tokens[0];
  try {
    if (cmd === "toroman") {
      if (tokens.length !== 2) return "ERR";
      const arg = tokens[1]!;
      if (!isValidDecimal(arg)) return "ERR";
      const n = parseInt(arg, 10);
      return toRoman(n);
    } else if (cmd === "fromroman") {
      if (tokens.length !== 2) return "ERR";
      const arg = tokens[1]!;
      return String(fromRoman(arg));
    } else if (cmd === "add") {
      if (tokens.length !== 3) return "ERR";
      const a = fromRoman(tokens[1]!);
      const b = fromRoman(tokens[2]!);
      const sum = a + b;
      return toRoman(sum);
    } else {
      return "ERR";
    }
  } catch {
    return "ERR";
  }
}

const decoder = new TextDecoder();
const buffer = new Uint8Array(65536);
let pending = "";
const out: string[] = [];

while (true) {
  const n = await Deno.stdin.read(buffer);
  if (n === null) break;
  pending += decoder.decode(buffer.subarray(0, n), { stream: true });
}

pending += decoder.decode();

const lines = pending.split("\n");
for (const rawLine of lines) {
  const line = rawLine.replace(/\r$/, "");
  if (line.trim() === "") continue;
  out.push(processLine(line));
}

await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + (out.length > 0 ? "\n" : "")));
