// Read k from the first line, then the rest of stdin as the text.
// Print up to k most frequent words: "word count", count desc, ties by word asc.

function isWordChar(c: number): boolean {
  // a-z
  if (c >= 0x61 && c <= 0x7a) return true;
  // 0-9
  if (c >= 0x30 && c <= 0x39) return true;
  return false;
}

function toLowerByte(c: number): number {
  // A-Z -> a-z
  if (c >= 0x41 && c <= 0x5a) return c + 0x20;
  return c;
}

async function readAllStdin(): Promise<Uint8Array> {
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(65536);
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    chunks.push(buf.slice(0, n));
    if (n === 0) break;
  }
  let total = 0;
  for (const c of chunks) total += c.length;
  const out = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) {
    out.set(c, off);
    off += c.length;
  }
  return out;
}

function main(data: Uint8Array): void {
  // Parse first line for k.
  let i = 0;
  const n = data.length;
  // Skip nothing; first line is up to first '\n' (or EOF).
  let k = 0;
  let sawDigit = false;
  while (i < n && data[i] !== 0x0a) {
    const b = data[i];
    if (b >= 0x30 && b <= 0x39) {
      k = k * 10 + (b - 0x30);
      sawDigit = true;
    } else if (b === 0x20 || b === 0x09 || b === 0x0d) {
      // whitespace, ignore
    } else {
      // unexpected; ignore
    }
    i++;
  }
  if (i < n && data[i] === 0x0a) i++;
  if (!sawDigit) k = 0;
  if (k < 0) k = 0;
  if (k > 1000) k = 1000;

  // Count words over the rest.
  const counts = new Map<string, number>();
  let cur: number[] = [];
  const flush = () => {
    if (cur.length > 0) {
      const s = String.fromCharCode(...cur);
      counts.set(s, (counts.get(s) ?? 0) + 1);
      cur = [];
    }
  };
  for (; i < n; i++) {
    const b = data[i];
    const lb = toLowerByte(b);
    if (isWordChar(lb)) {
      cur.push(lb);
    } else {
      flush();
    }
  }
  flush();

  // Sort by count desc, then word asc (byte order).
  const entries = Array.from(counts.entries());
  entries.sort((a, b) => {
    if (b[1] !== a[1]) return b[1] - a[1];
    // ascending byte order comparison
    const x = a[0];
    const y = b[0];
    const len = Math.min(x.length, y.length);
    for (let j = 0; j < len; j++) {
      const cx = x.charCodeAt(j);
      const cy = y.charCodeAt(j);
      if (cx !== cy) return cx - cy;
    }
    return x.length - y.length;
  });

  const limit = Math.min(k, entries.length);
  const lines: string[] = [];
  for (let j = 0; j < limit; j++) {
    lines.push(`${entries[j][0]} ${entries[j][1]}`);
  }
  if (lines.length > 0) {
    const outStr = lines.join("\n") + "\n";
    const enc = new TextEncoder().encode(outStr);
    Deno.stdout.write(enc);
  }
}

const data = await readAllStdin();
main(data);
