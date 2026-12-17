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
  let remaining = n;
  let result = "";
  for (const [value, symbol] of VALUES) {
    while (remaining >= value) {
      result += symbol;
      remaining -= value;
    }
  }
  return result;
}

function fromRoman(s: string): number {
  if (s.length === 0) {
    throw new Error("empty");
  }
  let i = 0;
  let total = 0;
  for (const [value, symbol] of VALUES) {
    while (s.startsWith(symbol, i)) {
      total += value;
      i += symbol.length;
    }
  }
  if (i !== s.length) {
    throw new Error("invalid numeral");
  }
  if (total < 1 || total > 3999 || toRoman(total) !== s) {
    throw new Error("non-canonical numeral");
  }
  return total;
}

function parseIntStrict(token: string): number {
  if (!/^[1-9][0-9]*$/.test(token)) {
    throw new Error("invalid integer");
  }
  const n = Number(token);
  if (!Number.isSafeInteger(n)) {
    throw new Error("invalid integer");
  }
  return n;
}

function processLine(line: string): string {
  const tokens = line.split(" ");
  if (tokens.length === 0 || tokens.some((t) => t.length === 0)) {
    return "ERR";
  }
  try {
    const cmd = tokens[0];
    if (cmd === "toroman") {
      if (tokens.length !== 2) return "ERR";
      const n = parseIntStrict(tokens[1]!);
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

async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const encoder = new TextEncoder();
  const reader = Deno.stdin.readable.getReader();
  const writer = Deno.stdout.writable.getWriter();

  let buffer = "";
  let output = "";

  const flushLine = (line: string): void => {
    const trimmed = line.replace(/\r$/, "");
    if (trimmed.trim() === "") return;
    output += processLine(trimmed) + "\n";
  };

  try {
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      let idx: number;
      while ((idx = buffer.indexOf("\n")) !== -1) {
        const line = buffer.slice(0, idx);
        buffer = buffer.slice(idx + 1);
        flushLine(line);
      }
    }
    buffer += decoder.decode();
    if (buffer.length > 0) {
      flushLine(buffer);
    }
    if (output.length > 0) {
      await writer.write(encoder.encode(output));
    }
  } finally {
    reader.releaseLock();
    writer.releaseLock();
  }
}

if (import.meta.main) {
  await main();
}
