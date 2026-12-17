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

function toRoman(n: number): string {
  if (!Number.isInteger(n) || n < 1 || n > 3999) return "ERR";
  let result = "";
  let rem = n;
  for (const [val, sym] of VALUES) {
    while (rem >= val) {
      result += sym;
      rem -= val;
    }
  }
  return result;
}

function fromRoman(s: string): number | null {
  if (!/^[MDCLXVI]+$/.test(s)) return null;
  let i = 0;
  let total = 0;
  for (const [val, sym] of VALUES) {
    while (s.startsWith(sym, i)) {
      total += val;
      i += sym.length;
    }
  }
  if (i !== s.length) return null;
  if (toRoman(total) !== s) return null;
  return total;
}

function parseDecimal(s: string): number | null {
  if (!/^[1-9][0-9]*$/.test(s)) return null;
  const n = Number(s);
  if (!Number.isInteger(n) || n < 1 || n > 3999) return null;
  return n;
}

function handleLine(line: string): string {
  const tokens = line.split(" ");
  if (tokens.length === 0 || tokens[0] === "") return "ERR";
  const cmd = tokens[0];

  if (cmd === "toroman") {
    if (tokens.length !== 2) return "ERR";
    const n = parseDecimal(tokens[1]);
    if (n === null) return "ERR";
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
const input = decoder.decode(await Deno.stdin.readable ? await readAll(Deno.stdin) : new Uint8Array());
const lines = input.split(/\r?\n/);
const out: string[] = [];
for (const line of lines) {
  if (line.trim() === "") continue;
  out.push(handleLine(line));
}
await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + (out.length > 0 ? "\n" : "")));

async function readAll(r: Deno.Reader & { readable?: ReadableStream<Uint8Array> }): Promise<Uint8Array> {
  const chunks: Uint8Array[] = [];
  let total = 0;
  if (r.readable) {
    for await (const chunk of r.readable) {
      chunks.push(chunk);
      total += chunk.length;
    }
  } else {
    const buf = new Uint8Array(65536);
    while (true) {
      const n = await r.read(buf);
      if (n === null) break;
      chunks.push(buf.slice(0, n));
      total += n;
    }
  }
  const result = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) {
    result.set(c, off);
    off += c.length;
  }
  return result;
}
