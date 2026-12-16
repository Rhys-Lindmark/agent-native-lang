async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const chunks: string[] = [];
  const buf = new Uint8Array(65536);
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    chunks.push(decoder.decode(buf.subarray(0, n), { stream: true }));
  }
  chunks.push(decoder.decode());
  const text = chunks.join("");

  let sum = 0n;
  let prefix = 0n;
  let maxPrefix = 0n;

  for (const rawLine of text.split("\n")) {
    const line = rawLine.trim();
    if (line === "") continue;
    const x = BigInt(line);
    sum += x;
    prefix += x;
    if (prefix > maxPrefix) maxPrefix = prefix;
  }

  const out = `${sum.toString()}\n${maxPrefix.toString()}\n`;
  await Deno.stdout.write(new TextEncoder().encode(out));
}

if (import.meta.main) {
  await main();
}
