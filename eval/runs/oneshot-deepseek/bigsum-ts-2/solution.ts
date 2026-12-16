async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(1 << 16);
  let leftover = "";

  let sum = 0n;
  let prefix = 0n;
  let maxPrefix = 0n;

  const processLine = (line: string): void => {
    const t = line.trim();
    if (t === "") return;
    const x = BigInt(t);
    sum += x;
    prefix += x;
    if (prefix > maxPrefix) maxPrefix = prefix;
  };

  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    leftover += decoder.decode(buf.subarray(0, n), { stream: true });
    let idx: number;
    while ((idx = leftover.indexOf("\n")) !== -1) {
      processLine(leftover.slice(0, idx));
      leftover = leftover.slice(idx + 1);
    }
  }
  leftover += decoder.decode();
  if (leftover.length > 0) processLine(leftover);

  await Deno.stdout.write(new TextEncoder().encode(`${sum}\n${maxPrefix}\n`));
}

await main();
