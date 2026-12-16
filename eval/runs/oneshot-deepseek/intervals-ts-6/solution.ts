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
  const input: string = decoder.decode(all);

  const tokens: string[] = input.split(/\s+/).filter((t: string) => t.length > 0);

  if (tokens.length === 0) return;

  let idx = 0;
  const n: number = parseInt(tokens[idx++], 10);

  if (n === 0) return;

  const intervals: Array<[number, number]> = [];
  for (let i = 0; i < n; i++) {
    const a: number = parseInt(tokens[idx++], 10);
    const b: number = parseInt(tokens[idx++], 10);
    intervals.push([a, b]);
  }

  intervals.sort((x: [number, number], y: [number, number]) => {
    if (x[0] !== y[0]) return x[0] - y[0];
    return x[1] - y[1];
  });

  const merged: Array<[number, number]> = [];
  let curA: number = intervals[0][0];
  let curB: number = intervals[0][1];

  for (let i = 1; i < intervals.length; i++) {
    const [a, b] = intervals[i];
    if (a <= curB + 1) {
      if (b > curB) curB = b;
    } else {
      merged.push([curA, curB]);
      curA = a;
      curB = b;
    }
  }
  merged.push([curA, curB]);

  const outParts: string[] = [];
  for (const [a, b] of merged) {
    outParts.push(`${a} ${b}`);
  }
  const encoder = new TextEncoder();
  await Deno.stdout.write(encoder.encode(outParts.join("\n") + "\n"));
}

await main();
