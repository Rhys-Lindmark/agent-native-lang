async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const buffer = new Uint8Array(1 << 16);

  let leftover = "";
  let sum = 0n;
  let prefix = 0n;
  let maxPrefix = 0n;

  const processLine = (line: string): void => {
    const trimmed = line.trim();
    if (trimmed === "") return;
    const x = BigInt(trimmed);
    sum += x;
    prefix += x;
    if (prefix > maxPrefix) maxPrefix = prefix;
  };

  while (true) {
    const n = await Deno.stdin.read(buffer);
    if (n === null) break;
    leftover += decoder.decode(buffer.subarray(0, n), { stream: true });
    let idx: number;
    while ((idx = leftover.indexOf("\n")) !== -1) {
      const line = leftover.slice(0, idx);
      leftover = leftover.slice(idx + 1);
      processLine(line);
    }
  }
  leftover += decoder.decode();
  if (leftover.length > 0) {
    processLine(leftover);
  }

  const out = `${sum.toString()}\n${maxPrefix.toString()}\n`;
  await Deno.stdout.write(new TextEncoder().encode(out));
}

await main();
