// Merge closed integer intervals that overlap or are adjacent.
// Reads from stdin, writes to stdout.

function main(): void {
  const decoder = new TextDecoder();
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(65536);
  while (true) {
    const n = Deno.stdin.readSync(buf);
    if (n === null) break;
    chunks.push(buf.slice(0, n));
  }

  let total = 0;
  for (const c of chunks) total += c.length;
  const all = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) {
    all.set(c, off);
    off += c.length;
  }

  const input: string = decoder.decode(all).trim();
  if (input.length === 0) return;

  const tokens: string[] = input.split(/\s+/);
  let idx = 0;
  const n: number = parseInt(tokens[idx++], 10);

  if (n === 0) return;

  const intervals: Array<[number, number]> = [];
  for (let i = 0; i < n; i++) {
    const a: number = parseInt(tokens[idx++], 10);
    const b: number = parseInt(tokens[idx++], 10);
    intervals.push([a, b]);
  }

  intervals.sort((x, y) => (x[0] !== y[0] ? x[0] - y[0] : x[1] - y[1]));

  const merged: Array<[number, number]> = [];
  for (const [a, b] of intervals) {
    if (merged.length === 0) {
      merged.push([a, b]);
      continue;
    }
    const last = merged[merged.length - 1];
    // Overlap or adjacent: next start <= last end + 1
    if (a <= last[1] + 1) {
      if (b > last[1]) last[1] = b;
    } else {
      merged.push([a, b]);
    }
  }

  const out: string[] = merged.map(([a, b]) => `${a} ${b}`);
  Deno.stdout.writeSync(new TextEncoder().encode(out.join("\n") + (out.length > 0 ? "\n" : "")));
}

main();
