async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(65536);

  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    chunks.push(buf.slice(0, n));
  }

  const total = chunks.reduce((acc, c) => acc + c.length, 0);
  const all = new Uint8Array(total);
  let offset = 0;
  for (const c of chunks) {
    all.set(c, offset);
    offset += c.length;
  }

  const raw = decoder.decode(all);

  let sum = 0n;
  let prefix = 0n;
  let maxPrefix = 0n;

  for (const line of raw.split("\n")) {
    const trimmed = line.trim();
    if (trimmed === "") continue;
    const x = BigInt(trimmed);
    sum += x;
    prefix += x;
    if (prefix > maxPrefix) maxPrefix = prefix;
  }

  const encoder = new TextEncoder();
  await Deno.stdout.write(encoder.encode(`${sum}\n${maxPrefix}\n`));
}

if (import.meta.main) {
  await main();
}
