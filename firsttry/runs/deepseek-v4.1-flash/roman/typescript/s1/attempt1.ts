import * as readline from "node:readline";

const VALUES: [number, string][] = [
  [1000, "M"], [900, "CM"], [500, "D"], [400, "CD"],
  [100, "C"], [90, "XC"], [50, "L"], [40, "XL"],
  [10, "X"], [9, "IX"], [5, "V"], [4, "IV"], [1, "I"],
];

function toRoman(n: number): string {
  let s = "";
  for (const [v, r] of VALUES) {
    while (n >= v) {
      s += r;
      n -= v;
    }
  }
  return s;
}

const ROMAN_RE = /^M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$/;

function fromRoman(s: string): number | null {
  if (s.length === 0) return null;
  if (!ROMAN_RE.test(s)) return null;
  let i = 0;
  let total = 0;
  for (const [v, r] of VALUES) {
    while (s.startsWith(r, i)) {
      total += v;
      i += r.length;
    }
  }
  if (i !== s.length) return null;
  if (total < 1 || total > 3999) return null;
  return total;
}

function isValidInt(s: string): boolean {
  return /^[1-9][0-9]*$/.test(s);
}

function processLine(line: string): string {
  const tokens = line.split(" ");
  if (tokens.length === 0 || tokens[0] === "") return "ERR";
  const cmd = tokens[0];
  if (cmd === "toroman") {
    if (tokens.length !== 2) return "ERR";
    const nStr = tokens[1]!;
    if (!isValidInt(nStr)) return "ERR";
    const n = Number(nStr);
    if (n < 1 || n > 3999) return "ERR";
    return toRoman(n);
  } else if (cmd === "fromroman") {
    if (tokens.length !== 2) return "ERR";
    const v = fromRoman(tokens[1]!);
    if (v === null) return "ERR";
    return v.toString();
  } else if (cmd === "add") {
    if (tokens.length !== 3) return "ERR";
    const a = fromRoman(tokens[1]!);
    const b = fromRoman(tokens[2]!);
    if (a === null || b === null) return "ERR";
    const sum = a + b;
    if (sum < 1 || sum > 3999) return "ERR";
    return toRoman(sum);
  } else {
    return "ERR";
  }
}

const rl = readline.createInterface({ input: process.stdin });

rl.on("line", (line: string) => {
  const trimmed = line.replace(/\r$/, "");
  if (trimmed.trim() === "") return;
  process.stdout.write(processLine(trimmed) + "\n");
});
