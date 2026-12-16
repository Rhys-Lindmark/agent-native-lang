async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const buffer = new Uint8Array(1 << 16);
  let leftover = "";

  let total = 0n;
  let currentPrefix = 0n;
  let maxPrefix = 0n;

  const processLine = (line: string): void => {
    const trimmed = line.trim();
    if (trimmed === "") return;
    const value = BigInt(trimmed);
    total += value;
    currentPrefix += value;
    if (currentPrefix > maxPrefix) {
      maxPrefix = currentPrefix;
    }
  };

  while (true) {
    const bytesRead = await Deno.stdin.read(buffer);
    if (bytesRead === null) break;
    leftover += decoder.decode(buffer.subarray(0, bytesRead), { stream: true });

    let newlineIndex: number;
    while ((newlineIndex = leftover.indexOf("\n")) !== -1) {
      const line = leftover.slice(0, newlineIndex);
      leftover = leftover.slice(newlineIndex + 1);
      processLine(line);
    }
  }

  leftover += decoder.decode();
  if (leftover.length > 0) {
    processLine(leftover);
  }

  const encoder = new TextEncoder();
  const output = `${total.toString()}\n${maxPrefix.toString()}\n`;
  await Deno.stdout.write(encoder.encode(output));
}

await main();
