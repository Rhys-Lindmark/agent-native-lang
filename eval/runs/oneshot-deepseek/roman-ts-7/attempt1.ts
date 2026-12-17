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
  if (i !== s.length) throw new Error("invalid characters");
  // Verify canonical form
  if (toRoman(total) !== s) throw new Error("non-canonical");
  return total;
}

function parseDecimal(s: string): number {
  if (!/^[1-9][0-9]*$/.test(s)) throw new Error("invalid decimal");
  return Number(s);
}

function processLine(line: string): string {
  const tokens = line.split(" ");
  try {
    if (tokens.length === 2 && tokens[0] === "toroman") {
      const n = parseDecimal(tokens[1]);
      return toRoman(n);
    }
    if (tokens.length === 2 && tokens[0] === "fromroman") {
      const n = fromRoman(tokens[1]);
      return String(n);
    }
    if (tokens.length === 3 && tokens[0] === "add") {
      const a = fromRoman(tokens[1]);
      const b = fromRoman(tokens[2]);
      return toRoman(a + b);
    }
    return "ERR";
  } catch {
    return "ERR";
  }
}

async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const buffer = new Uint8Array(65536);
  let pending = "";
  const out: string[] = [];

  while (true) {
    const n = await Deno.stdin.read(buffer);
    if (n === null) break;
    pending += decoder.decode(buffer.subarray(0, n), { stream: true });
    let idx: number;
    while ((idx = pending.indexOf("\n")) !== -1) {
      const line = pending.slice(0, idx);
      pending = pending.slice(idx + 1);
      const trimmed = line.replace(/\r$/, "");
      if (trimmed.trim() === "") continue;
      out.push(processLine(trimmed));
    }
  }
  pending += decoder.decode();
  if (pending.length > 0) {
    const trimmed = pending.replace(/\r$/, "");
    if (trimmed.trim() !== "") out.push(processLine(trimmed));
  }

  if (out.length > 0) {
    await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
  }
}

if (import.meta.main) {
  await main();
}
