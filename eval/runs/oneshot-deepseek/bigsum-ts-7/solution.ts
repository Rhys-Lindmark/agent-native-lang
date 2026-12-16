async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const buffer = new Uint8Array(1 << 16);
  let leftover = "";
  let total = 0n;
  let running = 0n;
  let maxPrefix = 0n;

  const processLine = (line: string): void => {
    const trimmed = line.trim();
    if (trimmed === "") return;
    const x = BigInt(trimmed);
    total += x;
    running += x;
    if (running > maxPrefix) maxPrefix = running;
  };

  while (true) {
    const n = await Deno.stdin.read(buffer);
    if (n === null) break;
    leftover += decoder.decode(buffer.subarray(0, n), { stream: true });
    let idx: number;
    while ((idx = leftover.indexOf("\n")) !== -1) {
      processLine(leftover.slice(0, idx));
      leftover = leftover.slice(idx + 1);
    }
  }
  leftover += decoder.decode();
  if (leftover.length > 0) {
    processLine(leftover);
  }

  const out = `${total}\n${maxPrefix}\n`;
  await Deno.stdout.write(new TextEncoder().encode(out));
}

await main();
