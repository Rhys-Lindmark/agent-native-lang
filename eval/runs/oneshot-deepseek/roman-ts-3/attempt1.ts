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
  if (!Number.isInteger(n) || n < 1 || n > 3999) {
    throw new Error("out of range");
  }
  let result = "";
  let remaining = n;
  for (const [value, symbol] of VALUES) {
    while (remaining >= value) {
      result += symbol;
      remaining -= value;
    }
  }
  return result;
}

function fromRoman(s: string): number {
  if (s.length === 0) throw new Error("empty");
  let i = 0;
  let total = 0;
  for (const [value, symbol] of VALUES) {
    while (s.startsWith(symbol, i)) {
      total += value;
      i += symbol.length;
    }
  }
  if (i !== s.length) throw new Error("invalid");
  // Verify canonical form
  if (toRoman(total) !== s) throw new Error("non-canonical");
  return total;
}

function parseDecimal(s: string): number {
  if (!/^[1-9][0-9]*$/.test(s)) throw new Error("invalid decimal");
  const n = Number(s);
  if (!Number.isSafeInteger(n)) throw new Error("too large");
  return n;
}

function processLine(line: string): string {
  const tokens = line.split(" ");
  if (tokens.some((t) => t === "")) return "ERR";
  if (tokens.length === 0) return "ERR";
  const cmd = tokens[0];
  try {
    if (cmd === "toroman") {
      if (tokens.length !== 2) return "ERR";
      const n = parseDecimal(tokens[1]!);
      return toRoman(n);
    } else if (cmd === "fromroman") {
      if (tokens.length !== 2) return "ERR";
      return String(fromRoman(tokens[1]!));
    } else if (cmd === "add") {
      if (tokens.length !== 3) return "ERR";
      const a = fromRoman(tokens[1]!);
      const b = fromRoman(tokens[2]!);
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
const input = decoder.decode(Deno.readAllSync(Deno.stdin));
const lines = input.split(/\r?\n/);
const output: string[] = [];
for (const line of lines) {
  if (line.trim() === "") continue;
  output.push(processLine(line));
}
Deno.stdout.writeSync(new TextEncoder().encode(output.join("\n") + (output.length > 0 ? "\n" : "")));
