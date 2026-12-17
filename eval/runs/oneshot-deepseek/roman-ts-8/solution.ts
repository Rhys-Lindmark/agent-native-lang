const ROMAN_VALUES: ReadonlyArray<[number, string]> = [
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
  if (!Number.isInteger(n) || n < 1 || n > 3999) {
    throw new Error("out of range");
  }
  let result = "";
  let remaining = n;
  for (const [value, numeral] of ROMAN_VALUES) {
    while (remaining >= value) {
      result += numeral;
      remaining -= value;
    }
  }
  return result;
}

function fromRoman(s: string): number {
  if (s.length === 0) throw new Error("empty");
  let pos = 0;
  let total = 0;
  for (const [value, numeral] of ROMAN_VALUES) {
    while (s.startsWith(numeral, pos)) {
      total += value;
      pos += numeral.length;
    }
  }
  if (pos !== s.length) throw new Error("invalid");
  if (toRoman(total) !== s) throw new Error("non-canonical");
  return total;
}

function isDecimalNoLeadingZero(s: string): boolean {
  if (s.length === 0) return false;
  if (!/^[0-9]+$/.test(s)) return false;
  if (s.length > 1 && s[0] === "0") return false;
  return true;
}

function processLine(line: string): string {
  const tokens = line.split(" ");
  if (tokens.length === 0 || tokens[0] === "") return "ERR";

  const cmd = tokens[0];

  try {
    if (cmd === "toroman") {
      if (tokens.length !== 2) return "ERR";
      const arg = tokens[1];
      if (!isDecimalNoLeadingZero(arg)) return "ERR";
      const n = Number(arg);
      if (!Number.isSafeInteger(n)) return "ERR";
      return toRoman(n);
    } else if (cmd === "fromroman") {
      if (tokens.length !== 2) return "ERR";
      return String(fromRoman(tokens[1]));
    } else if (cmd === "add") {
      if (tokens.length !== 3) return "ERR";
      const a = fromRoman(tokens[1]);
      const b = fromRoman(tokens[2]);
      const sum = a + b;
      if (sum < 1 || sum > 3999) return "ERR";
      return toRoman(sum);
    } else {
      return "ERR";
    }
  } catch {
    return "ERR";
  }
}

const decoder = new TextDecoder();
const chunks: Uint8Array[] = [];
for await (const chunk of Deno.stdin.readable) {
  chunks.push(chunk);
}
let totalLen = 0;
for (const c of chunks) totalLen += c.length;
const buf = new Uint8Array(totalLen);
let offset = 0;
for (const c of chunks) {
  buf.set(c, offset);
  offset += c.length;
}
const input = decoder.decode(buf);
const lines = input.split("\n");
const out: string[] = [];
for (const rawLine of lines) {
  const line = rawLine.replace(/\r$/, "");
  if (line.trim() === "") continue;
  out.push(processLine(line));
}
await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + (out.length ? "\n" : "")));
