import * as readline from "node:readline";

const values: [number, string][] = [
  [1000, "M"], [900, "CM"], [500, "D"], [400, "CD"],
  [100, "C"], [90, "XC"], [50, "L"], [40, "XL"],
  [10, "X"], [9, "IX"], [5, "V"], [4, "IV"], [1, "I"],
];

function toRoman(n: number): string {
  let s = "";
  for (const [v, r] of values) {
    while (n >= v) {
      s += r;
      n -= v;
    }
  }
  return s;
}

const romanMap: Map<string, number> = new Map();
for (let i = 1; i <= 3999; i++) {
  romanMap.set(toRoman(i), i);
}

function parseRoman(s: string): number | null {
  const v = romanMap.get(s);
  return v === undefined ? null : v;
}

function isValidDecimal(s: string): boolean {
  return /^[1-9][0-9]*$/.test(s);
}

function processLine(line: string): string {
  const tokens = line.split(" ");
  if (tokens.length === 0 || tokens[0] === "") return "ERR";
  const cmd = tokens[0];
  if (cmd === "toroman") {
    if (tokens.length !== 2) return "ERR";
    const arg = tokens[1];
    if (!isValidDecimal(arg)) return "ERR";
    const n = parseInt(arg, 10);
    if (n < 1 || n > 3999) return "ERR";
    return toRoman(n);
  } else if (cmd === "fromroman") {
    if (tokens.length !== 2) return "ERR";
    const v = parseRoman(tokens[1]);
    return v === null ? "ERR" : String(v);
  } else if (cmd === "add") {
    if (tokens.length !== 3) return "ERR";
    const a = parseRoman(tokens[1]);
    const b = parseRoman(tokens[2]);
    if (a === null || b === null) return "ERR";
    const sum = a + b;
    if (sum < 1 || sum > 3999) return "ERR";
    return toRoman(sum);
  }
  return "ERR";
}

const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
rl.on("line", (line: string) => {
  if (line.trim() === "") return;
  process.stdout.write(processLine(line) + "\n");
});
