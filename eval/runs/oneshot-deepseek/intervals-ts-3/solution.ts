async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(65536);
  while (true) {
    const n = await Deno.stdin.read(buf);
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
  const input = decoder.decode(all);
  const tokens = input.split(/\s+/).filter((t) => t.length > 0);
  if (tokens.length === 0) return;
  const n = parseInt(tokens[0]!, 10);
  if (n === 0) return;

  const intervals: [number, number][] = [];
  for (let i = 0; i < n; i++) {
    const a = parseInt(tokens[1 + i * 2]!, 10);
    const b = parseInt(tokens[2 + i * 2]!, 10);
    intervals.push([a, b]);
  }

  intervals.sort((x, y) => x[0] - y[0] || x[1] - y[1]);

  const merged: [number, number][] = [];
  let curStart = intervals[0]![0];
  let curEnd = intervals[0]![1];

  for (let i = 1; i < intervals.length; i++) {
    const [s, e] = intervals[i]!;
    if (s <= curEnd + 1) {
      if (e > curEnd) curEnd = e;
    } else {
      merged.push([curStart, curEnd]);
      curStart = s;
      curEnd = e;
    }
  }
  merged.push([curStart, curEnd]);

  const encoder = new TextEncoder();
  let out = "";
  for (const [a, b] of merged) {
    out += `${a} ${b}\n`;
  }
  Deno.stdout.writeSync(encoder.encode(out));
}

await main();
