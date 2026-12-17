// Roman numeral converter (integers 1..3999).
// Reads queries from stdin, one per non-blank line, and prints one result per line.

const VALUES: ReadonlyArray<readonly [number, string]> = [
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

const DIGIT: Record<string, number> = {
  I: 1,
  V: 5,
  X: 10,
  L: 50,
  C: 100,
  D: 500,
  M: 1000,
};

// Canonical numeral for n, assuming 1 <= n <= 3999.
function toRoman(n: number): string {
  let rest = n;
  let out = "";
  for (const [value, symbol] of VALUES) {
    while (rest >= value) {
      out += symbol;
      rest -= value;
    }
  }
  return out;
}

// Returns the value of a canonical numeral in 1..3999, or null if invalid.
function fromRoman(s: string): number | null {
  if (!/^[MDCLXVI]+$/.test(s)) {
    return null;
  }
  let total = 0;
  for (let i = 0; i < s.length; i++) {
    const cur = DIGIT[s[i]] ?? 0;
    const next = i + 1 < s.length ? (DIGIT[s[i + 1]] ?? 0) : 0;
    total += cur < next ? -cur : cur;
  }
  if (total < 1 || total > 3999) {
    return null;
  }
  // Only the canonical spelling is accepted (rejects IIII, IC, VX, ...).
  return toRoman(total) === s ? total : null;
}

function handle(line: string): string {
  const tokens = line.split(" ");
  const cmd = tokens[0];

  if (cmd === "toroman") {
    if (tokens.length !== 2) {
      return "ERR";
    }
    const text = tokens[1];
    if (!/^[1-9][0-9]*$/.test(text)) {
      return "ERR";
    }
    const n = Number(text);
    if (!(n >= 1 && n <= 3999)) {
      return "ERR";
    }
    return toRoman(n);
  }

  if (cmd === "fromroman") {
    if (tokens.length !== 2) {
      return "ERR";
    }
    const value = fromRoman(tokens[1]);
    return value === null ? "ERR" : String(value);
  }

  if (cmd === "add") {
    if (tokens.length !== 3) {
      return "ERR";
    }
    const a = fromRoman(tokens[1]);
    const b = fromRoman(tokens[2]);
    if (a === null || b === null) {
      return "ERR";
    }
    const sum = a + b;
    if (sum < 1 || sum > 3999) {
      return "ERR";
    }
    return toRoman(sum);
  }

  return "ERR";
}

async function readStdin(): Promise<string> {
  const decoder = new TextDecoder();
  let text = "";
  for await (const chunk of Deno.stdin.readable) {
    text += decoder.decode(chunk, { stream: true });
  }
  text += decoder.decode();
  return text;
}

const input = await readStdin();
const results: string[] = [];
for (const raw of input.split("\n")) {
  const line = raw.replace(/\r$/, "").trim();
  if (line === "") {
    continue;
  }
  results.push(handle(line));
}
if (results.length > 0) {
  console.log(results.join("\n"));
}
