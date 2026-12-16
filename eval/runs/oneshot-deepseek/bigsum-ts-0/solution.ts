async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(1 << 16);
  let text = "";
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    text += decoder.decode(buf.subarray(0, n), { stream: true });
  }
  text += decoder.decode();

  let total = 0n;
  let running = 0n;
  let maxPrefix = 0n;

  for (const rawLine of text.split("\n")) {
    const line = rawLine.trim();
    if (line === "") continue;
    const x = BigInt(line);
    total += x;
    running += x;
    if (running > maxPrefix) maxPrefix = running;
  }

  const out = `${total.toString()}\n${maxPrefix.toString()}\n`;
  await Deno.stdout.write(new TextEncoder().encode(out));
}

await main();
