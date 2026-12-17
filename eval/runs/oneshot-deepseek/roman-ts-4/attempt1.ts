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
  for (const [value, numeral] of VALUES) {
    while (n >= value) {
      result += numeral;
      n -= value;
    }
  }
  return result;
}

const ROMAN_MAP: Map<string, number> = new Map();
for (const [value, numeral] of VALUES) {
  ROMAN_MAP.set(numeral, value);
}

function fromRoman(s: string): number | null {
  if (s.length === 0) return null;
  let i = 0;
  let total = 0;
  while (i < s.length) {
    // Try two-character token first
    if (i + 1 < s.length) {
      const two = s.substring(i, i + 2);
      const v = ROMAN_MAP.get(two);
      if (v !== undefined) {
        total += v;
        i += 2;
        continue;
      }
    }
    const one = s[i];
    const v = ROMAN_MAP.get(one);
    if (v === undefined) return null;
    total += v;
    i += 1;
  }
  // Validate canonical: must round-trip
  if (total < 1 || total > 3999) return null;
  if (toRoman(total) !== s) return null;
  return total;
}

function isValidDecimal(s: string): boolean {
  if (s.length === 0) return false;
  if (s[0] === "0") return false;
  for (const c of s) {
    if (c < "0" || c > "9") return false;
  }
  return true;
}

function processLine(line: string): string {
  const tokens = line.split(" ");
  if (tokens.length === 0 || tokens[0] === "") return "ERR";
  const cmd = tokens[0];

  if (cmd === "toroman") {
    if (tokens.length !== 2) return "ERR";
    const arg = tokens[1];
    if (!isValidDecimal(arg)) return "ERR";
    const n = Number(arg);
    if (!Number.isInteger(n) || n < 1 || n > 3999) return "ERR";
    return toRoman(n);
  }

  if (cmd === "fromroman") {
    if (tokens.length !== 2) return "ERR";
    const v = fromRoman(tokens[1]);
    if (v === null) return "ERR";
    return String(v);
  }

  if (cmd === "add") {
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
const input = decoder.decode(Deno.readAllSync(Deno.stdin));
const lines = input.split("\n");
const out: string[] = [];
for (const line of lines) {
  const trimmed = line.replace(/\r$/, "");
  if (trimmed.trim() === "") continue;
  out.push(processLine(trimmed));
}
Deno.stdout.writeSync(new TextEncoder().encode(out.join("\n") + (out.length > 0 ? "\n" : "")));
