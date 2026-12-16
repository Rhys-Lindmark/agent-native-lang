async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(1 << 16);
  let input = "";
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    input += decoder.decode(buf.subarray(0, n), { stream: true });
  }
  input += decoder.decode();

  const tokens = input.split(/\s+/).filter((t) => t.length > 0);
  if (tokens.length === 0) return;

  let idx = 0;
  const n = parseInt(tokens[idx++], 10);
  if (n === 0) return;

  const intervals: Array<[number, number]> = [];
  for (let i = 0; i < n; i++) {
    const a = parseInt(tokens[idx++], 10);
    const b = parseInt(tokens[idx++], 10);
    intervals.push([a, b]);
  }

  intervals.sort((x, y) => x[0] - y[0] || x[1] - y[1]);

  const out: string[] = [];
  let curA = intervals[0][0];
  let curB = intervals[0][1];

  for (let i = 1; i < intervals.length; i++) {
    const [a, b] = intervals[i];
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
