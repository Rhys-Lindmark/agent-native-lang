async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(1 << 16);
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    chunks.push(buf.slice(0, n));
  }
  let text = "";
  for (const c of chunks) text += decoder.decode(c, { stream: true });
  text += decoder.decode();

  const tokens = text.split(/\s+/).filter((t) => t.length > 0);
  if (tokens.length === 0) return;

  const n = parseInt(tokens[0]!, 10);
  if (n === 0) return;

  const intervals: [number, number][] = new Array(n);
  let idx = 1;
  for (let i = 0; i < n; i++) {
    const a = parseInt(tokens[idx++]!, 10);
    const b = parseInt(tokens[idx++]!, 10);
    intervals[i] = [a, b];
  }

  intervals.sort((x, y) => (x[0] - y[0]) || (x[1] - y[1]));

  const out: string[] = [];
  let [curA, curB] = intervals[0]!;
  for (let i = 1; i < n; i++) {
    const [a, b] = intervals[i]!;
    if (a <= curB + 1) {
      if (b > curB) curB = b;
    } else {
      out.push(`${curA} ${curB}`);
      curA = a;
      curB = b;
    }
  }
  out.push(`${curA} ${curB}`);

  const encoder = new TextEncoder();
  await Deno.stdout.write(encoder.encode(out.join("\n") + "\n"));
}

await main();
