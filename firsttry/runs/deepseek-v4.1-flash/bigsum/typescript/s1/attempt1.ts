import * as fs from "node:fs";

function main(): void {
  let data: string;
  try {
    data = fs.readFileSync(0, "utf8");
  } catch {
    process.stdout.write("ERR\n");
    return;
  }

  const lines = data.split(/\r?\n/);
  let total = 0n;
  let prefix = 0n;
  let maxPrefix = 0n;
  let count = 0;

  for (const raw of lines) {
    const line = raw.trim();
    if (line === "") continue;
    if (!/^[+-]?\d+$/.test(line)) {
      process.stdout.write("ERR\n");
      return;
    }
    let v: bigint;
    try {
      v = BigInt(line);
    } catch {
      process.stdout.write("ERR\n");
      return;
    }
    count++;
    if (count > 100000) {
      process.stdout.write("ERR\n");
      return;
    }
    total += v;
    prefix += v;
    if (prefix > maxPrefix) maxPrefix = prefix;
  }

  process.stdout.write(total.toString() + "\n" + maxPrefix.toString() + "\n");
}

try {
  main();
} catch {
  process.stdout.write("ERR\n");
}
process.exitCode = 0;
