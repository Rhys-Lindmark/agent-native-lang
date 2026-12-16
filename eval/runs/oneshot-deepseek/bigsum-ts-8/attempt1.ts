async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const raw = decoder.decode(await Deno.readAll(Deno.stdin));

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
